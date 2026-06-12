import asyncio
import json
import logging
import os
import aiohttp
import websockets
from telegram import Bot
from telegram.constants import ParseMode
from datetime import datetime
from zoneinfo import ZoneInfo

WIB = ZoneInfo("Asia/Jakarta")

# ── Konfigurasi ──────────────────────────────────────────────
TELEGRAM_TOKEN = "8937333119:AAEQ18aQ17J01AtU8bV3CN3X8neLSg5tybA"
CHAT_ID        = "1381723850"

# Daftar wallet yang ingin di-track (bisa lebih dari satu)
WALLETS_TO_TRACK = [
    "0x6E0baD2c077d699841F1929b45bfb93FAfBEd395",
    "0x75e7488ac067F07948739BFB550213b47db094bb",
    "0xd19Dce537125DfB5E76d7131668C4d5E4172B56c",
    "0xE2e8fa23dDa79231e4bd237321Fd843fD7e9e0a7",
    "0x150c8A0AfF9cAEFE3ce92658AfA302e0172D1056",
    "0xB5893a55965A4a01C239f852D93aC47942415231",
    "0xffa8DB7B38579e6A2D14f9B347a9acE4d044cD54",
    "0x80952Ba07Edf0B100A3aA724d113A6DE9992d70c",
    "0x7313e2Be11d843482e7d10fe3b04D2abF72E8839",
    "0x3Cf3D6318b7FABAe8e2B3D1e851aA60c94445385",
    "0x8def9f50456c6c4e37fa5d3d57f108ed23992dae",
    "0xecb63caa47c7c4e77f60f1ce858cf28dc2b82b00",
    "Oxe44bd27c9f10fa2189fdb3ab4b4f0e460da29ea8",
    "0xe44bd27c9f10fa2f89fdb3ab4b4f0e460da29ea8"
]

# Minimal nilai USD untuk notifikasi trade (0 = semua trade)
MIN_USD_SIZE = float(os.getenv("MIN_USD_SIZE", "1000"))

# ── Logging ───────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

bot = Bot(token=TELEGRAM_TOKEN)

# ── Helper ────────────────────────────────────────────────────
def short_addr(addr: str) -> str:
    return f"{addr[:6]}...{addr[-4:]}"

def fmt_number(n) -> str:
    try:
        return f"{float(n):,.2f}"
    except Exception:
        return str(n)

async def send(msg: str):
    try:
        await bot.send_message(
            chat_id=CHAT_ID,
            text=msg,
            parse_mode=ParseMode.HTML,
        )
    except Exception as e:
        log.error(f"Gagal kirim pesan Telegram: {e}")

# ── Formatter Pesan ───────────────────────────────────────────
def fmt_trade(wallet: str, fill: dict) -> str:
    side   = "🟢 LONG / BUY" if fill.get("side") == "B" else "🔴 SHORT / SELL"
    coin   = fill.get("coin", "?")
    sz     = fmt_number(fill.get("sz", 0))
    px     = fmt_number(fill.get("px", 0))
    usd    = fmt_number(float(fill.get("sz", 0)) * float(fill.get("px", 0)))
    ts     = datetime.fromtimestamp(fill.get("time", 0) / 1000, tz=WIB).strftime("%H:%M:%S WIB")
    otype  = fill.get("orderType", "")
    return (
        f"⚡ <b>TRADE TERDETEKSI</b>\n"
        f"👛 Wallet: <code>{short_addr(wallet)}</code>\n"
        f"─────────────────\n"
        f"📌 Pair   : <b>{coin}-PERP</b>\n"
        f"📊 Arah   : {side}\n"
        f"💰 Size   : {sz} {coin}\n"
        f"💵 Harga  : ${px}\n"
        f"🔢 Total  : <b>${usd}</b>\n"
        f"📋 Tipe   : {otype}\n"
        f"🕐 Waktu  : {ts}\n"
        f"─────────────────\n"
        f"🔗 <a href='https://app.hyperliquid.xyz/explorer/address/{wallet}'>Lihat di Explorer</a>"
    )

def fmt_transfer(wallet: str, tx: dict) -> str:
    delta  = tx.get("delta", {})
    ttype  = delta.get("type", "transfer")
    amount = fmt_number(delta.get("usdc", 0))
    ts     = datetime.fromtimestamp(tx.get("time", 0) / 1000, tz=WIB).strftime("%H:%M:%S WIB")
    if ttype == "deposit":
        emoji, label = "📥", "DEPOSIT"
    elif ttype == "withdraw":
        emoji, label = "📤", "WITHDRAW"
    else:
        emoji, label = "🔄", "TRANSFER"
    return (
        f"{emoji} <b>{label} TERDETEKSI</b>\n"
        f"👛 Wallet: <code>{short_addr(wallet)}</code>\n"
        f"─────────────────\n"
        f"💵 Jumlah : <b>${amount} USDC</b>\n"
        f"🕐 Waktu  : {ts}\n"
        f"─────────────────\n"
        f"🔗 <a href='https://app.hyperliquid.xyz/explorer/address/{wallet}'>Lihat di Explorer</a>"
    )

# ── Polling REST (fills + transfers) ─────────────────────────
HL_API = "https://api.hyperliquid.xyz/info"

async def fetch_recent_fills(session: aiohttp.ClientSession, wallet: str):
    payload = {"type": "userFills", "user": wallet}
    async with session.post(HL_API, json=payload) as r:
        return await r.json()

async def fetch_recent_transfers(session: aiohttp.ClientSession, wallet: str):
    payload = {"type": "userNonFundingLedgerUpdates", "user": wallet}
    async with session.post(HL_API, json=payload) as r:
        return await r.json()

async def poll_wallet(session: aiohttp.ClientSession, wallet: str, seen_fills: set, seen_txs: set):
    # --- Fills (trades) ---
    try:
        fills = await fetch_recent_fills(session, wallet)
        for fill in fills[:10]:          # cek 10 fill terbaru
            fid = fill.get("oid") or fill.get("tid") or str(fill)
            if fid in seen_fills:
                continue
            seen_fills.add(fid)
            usd_val = float(fill.get("sz", 0)) * float(fill.get("px", 0))
            if usd_val >= MIN_USD_SIZE:
                await send(fmt_trade(wallet, fill))
    except Exception as e:
        log.warning(f"Error fetch fills {short_addr(wallet)}: {e}")

    # --- Transfers ---
    try:
        txs = await fetch_recent_transfers(session, wallet)
        for tx in txs[:10]:
            tid = tx.get("hash") or str(tx)
            if tid in seen_txs:
                continue
            seen_txs.add(tid)
            await send(fmt_transfer(wallet, tx))
    except Exception as e:
        log.warning(f"Error fetch transfers {short_addr(wallet)}: {e}")

# ── Main Loop ─────────────────────────────────────────────────
async def main():
    if not WALLETS_TO_TRACK:
        log.error("Tidak ada wallet! Set env WALLETS=0xABC,0xDEF ...")
        return

    await send(
        "🚀 <b>Hyperliquid Whale Tracker aktif!</b>\n"
        + "\n".join(f"👛 <code>{w}</code>" for w in WALLETS_TO_TRACK)
        + f"\n\n💡 Min. notif trade: <b>${MIN_USD_SIZE:,.0f}</b>"
    )
    log.info(f"Tracking {len(WALLETS_TO_TRACK)} wallet(s) ...")

    seen_fills:  dict[str, set] = {w: set() for w in WALLETS_TO_TRACK}
    seen_txs:    dict[str, set] = {w: set() for w in WALLETS_TO_TRACK}

    # Pre-populate agar tidak spam notif lama saat pertama jalan
    async with aiohttp.ClientSession() as session:
        for wallet in WALLETS_TO_TRACK:
            try:
                fills = await fetch_recent_fills(session, wallet)
                for f in fills:
                    fid = f.get("oid") or f.get("tid") or str(f)
                    seen_fills[wallet].add(fid)
                txs = await fetch_recent_transfers(session, wallet)
                for t in txs:
                    seen_txs[wallet].add(t.get("hash") or str(t))
                log.info(f"Pre-loaded {len(seen_fills[wallet])} fills, {len(seen_txs[wallet])} txs for {short_addr(wallet)}")
            except Exception as e:
                log.warning(f"Pre-load error {short_addr(wallet)}: {e}")

    # Loop polling setiap 15 detik
    async with aiohttp.ClientSession() as session:
        while True:
            for wallet in WALLETS_TO_TRACK:
                await poll_wallet(session, wallet, seen_fills[wallet], seen_txs[wallet])
            await asyncio.sleep(15)

if __name__ == "__main__":
    asyncio.run(main())

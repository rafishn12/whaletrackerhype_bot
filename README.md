# 🐋 Hyperliquid Whale Tracker Bot

Bot Telegram untuk memantau aktivitas wallet di Hyperliquid secara real-time.
Notifikasi: ✅ Semua trade | ✅ Deposit | ✅ Withdraw

---

## 📋 Yang Kamu Butuhkan

- Komputer/VPS dengan Python 3.10+
- Akun Telegram
- Koneksi internet

---

## 🚀 Panduan Setup (Step-by-Step)

### LANGKAH 1 — Buat Bot Telegram

1. Buka Telegram, cari **@BotFather**
2. Ketik `/newbot`
3. Ikuti instruksi (beri nama & username bot)
4. Salin **TOKEN** yang diberikan (contoh: `1234567890:ABCxyz...`)

### LANGKAH 2 — Dapatkan Chat ID Kamu

1. Cari **@userinfobot** di Telegram
2. Klik Start / kirim pesan apa saja
3. Bot akan membalas dengan **ID** kamu (contoh: `987654321`)

### LANGKAH 3 — Install Python (jika belum ada)

**Windows:**
- Download dari https://python.org/downloads
- Centang ✅ "Add Python to PATH" saat install

**Mac:**
```bash
brew install python
```

**Linux/VPS:**
```bash
sudo apt update && sudo apt install python3 python3-pip -y
```

### LANGKAH 4 — Salin File Bot

Ekstrak folder `hl_whale_bot` ke lokasi yang kamu inginkan, misalnya:
- Windows: `C:\Users\NamaKamu\hl_whale_bot\`
- Mac/Linux: `~/hl_whale_bot/`

### LANGKAH 5 — Install Dependensi

Buka terminal / command prompt, masuk ke folder bot:

```bash
cd hl_whale_bot
pip install -r requirements.txt
```

### LANGKAH 6 — Buat File Konfigurasi

Salin file `.env.example` menjadi `.env`:

```bash
# Mac/Linux
cp .env.example .env

# Windows (Command Prompt)
copy .env.example .env
```

Buka file `.env` dengan text editor (Notepad, VSCode, dll) dan isi:

```
TELEGRAM_TOKEN=TOKEN_DARI_BOTFATHER
CHAT_ID=ID_KAMU_DARI_USERINFOBOT
WALLETS=0xAlamatWalletWhale1,0xAlamatWalletWhale2
MIN_USD_SIZE=1000
```

> 💡 **Cara cari wallet whale:** Buka https://hyperdash.io → lihat leaderboard → salin address wallet yang ingin dipantau

### LANGKAH 7 — Jalankan Bot

**Mac/Linux:**
```bash
bash run.sh
```

**Windows:**
```bash
set /p TELEGRAM_TOKEN= < nul
# Cara mudah di Windows: edit langsung nilai di bot.py baris 10-11
python bot.py
```

Jika berhasil, kamu akan menerima pesan dari bot di Telegram! 🎉

---

## 🔄 Menjalankan Bot 24 Jam (Opsional)

### Opsi A — VPS/Linux dengan screen

```bash
screen -S whalebot
bash run.sh
# Tekan Ctrl+A lalu D untuk detach (bot tetap jalan)
```

### Opsi B — VPS/Linux dengan systemd (lebih stabil)

Buat file `/etc/systemd/system/whalebot.service`:
```ini
[Unit]
Description=Hyperliquid Whale Bot
After=network.target

[Service]
WorkingDirectory=/path/ke/hl_whale_bot
EnvironmentFile=/path/ke/hl_whale_bot/.env
ExecStart=/usr/bin/python3 /path/ke/hl_whale_bot/bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Lalu:
```bash
sudo systemctl enable whalebot
sudo systemctl start whalebot
```

---

## ⚙️ Pengaturan

| Variabel | Keterangan | Default |
|---|---|---|
| `TELEGRAM_TOKEN` | Token dari BotFather | wajib diisi |
| `CHAT_ID` | ID chat tujuan notifikasi | wajib diisi |
| `WALLETS` | Alamat wallet (pisah koma) | wajib diisi |
| `MIN_USD_SIZE` | Min. nilai trade untuk notif ($) | 1000 |

---

## 📱 Contoh Notifikasi

```
⚡ TRADE TERDETEKSI
👛 Wallet: 0xAbC1...3dEf
─────────────────
📌 Pair   : BTC-PERP
📊 Arah   : 🟢 LONG / BUY
💰 Size   : 0.50 BTC
💵 Harga  : $67,000.00
🔢 Total  : $33,500.00
📋 Tipe   : Market
🕐 Waktu  : 14:32:05 UTC
─────────────────
🔗 Lihat di Explorer
```

---

## ❓ Troubleshooting

**Bot tidak menerima pesan:**
- Pastikan token dan chat ID sudah benar
- Coba kirim `/start` ke bot kamu dulu di Telegram

**Error saat install:**
- Coba `pip3` instead of `pip`
- Pastikan Python 3.10+: `python --version`

**Tidak ada notifikasi:**
- Periksa wallet address sudah benar (format `0x...`)
- Cek apakah wallet tersebut punya aktivitas terbaru
- Turunkan `MIN_USD_SIZE` ke `0` untuk test

---

## ⚠️ Disclaimer

Bot ini hanya untuk memantau aktivitas publik on-chain.
Bukan saran finansial. Selalu lakukan riset sendiri (DYOR).

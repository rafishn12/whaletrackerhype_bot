#!/bin/bash
# Jalankan bot dengan membaca file .env secara otomatis
set -a
source "$(dirname "$0")/.env"
set +a
python "$(dirname "$0")/bot.py"

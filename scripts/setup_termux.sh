#!/data/data/com.termux/files/usr/bin/bash

set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT_DIR"

echo "[*] Updating Termux packages..."

pkg update -y
pkg install -y python python-numpy python-cffi portaudio

echo "[*] Installing Python dependencies..."

python -m pip install --upgrade pip
python -m pip install sounddevice

echo "[+] Termux setup finished."

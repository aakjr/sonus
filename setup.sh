#!/usr/bin/env bash

set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "================================"
echo "       SONUS INSTALLER"
echo "================================"

cd "$ROOT_DIR"

if [ -d "/data/data/com.termux/files/usr" ]; then
    echo "[*] Android Termux detected."
    bash scripts/setup_termux.sh

elif [ "$(uname -s)" = "Linux" ]; then
    echo "[*] Linux detected."
    bash scripts/setup_linux.sh

else
    echo "[!] Unsupported operating system."
    exit 1
fi

echo
echo "[+] Sonus setup complete."
echo "    Start with: ./sonus"

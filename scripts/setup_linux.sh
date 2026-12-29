cat > scripts/setup_linux.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

run_root() {
    if [ "$EUID" -eq 0 ]; then
        "$@"
    elif command -v doas >/dev/null 2>&1; then
        echo "[*] Administrator permission required (doas)."
        doas "$@"
    elif command -v sudo >/dev/null 2>&1; then
        echo "[*] Administrator permission required (sudo)."
        sudo "$@"
    else
        echo "[!] Neither doas nor sudo was found."
        exit 1
    fi
}

echo "[*] Checking system dependencies..."

if command -v pacman >/dev/null 2>&1; then
    echo "[*] Arch-based distribution detected."
    run_root pacman -S --needed python python-pip portaudio

elif command -v apt-get >/dev/null 2>&1; then
    echo "[*] Debian-based distribution detected."
    run_root apt-get update
    run_root apt-get install -y \
        python3 python3-venv python3-pip portaudio19-dev

elif command -v dnf >/dev/null 2>&1; then
    echo "[*] Fedora-based distribution detected."
    run_root dnf install -y python3 python3-pip portaudio portaudio-devel

else
    echo "[!] Unsupported package manager."
    echo "Install Python 3, pip, venv and PortAudio manually."
    exit 1
fi

echo "[*] Creating virtual environment..."

if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi

echo "[*] Installing Python dependencies..."

.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

echo "[+] Linux setup finished."
EOF

chmod +x scripts/setup_linux.sh

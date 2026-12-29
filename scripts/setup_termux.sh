
#!/data/data/com.termux/files/usr/bin/bash

set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
API_URL="https://github.com/termux/termux-api/releases/latest"

cd "$ROOT_DIR"

echo "[*] Updating Termux packages..."

pkg update -y
pkg install -y python python-numpy portaudio termux-api

echo "[*] Installing Python dependencies..."

python -m pip install sounddevice

echo "[*] Checking Termux:API Android app..."

if ! pm path com.termux.api >/dev/null 2>&1; then
    echo
    echo "[!] Termux:API Android app is not installed."
    echo
    echo "Install it from the official releases:"
    echo "$API_URL"
    echo
    echo "IMPORTANT:"
    echo "- Install an APK compatible with your Termux installation source."
    echo "- Termux and Termux:API must come from the same distribution source."
    echo "- Rerun ./setup.sh after installation."
    echo

    am start -a android.intent.action.VIEW -d "$API_URL" >/dev/null 2>&1 || true

    exit 1
fi

echo "[+] Termux:API Android app detected."

echo "[*] Checking microphone access..."

if ! termux-microphone-record -d 1 -f "$ROOT_DIR/.mic-test.wav"; then
    echo
    echo "[!] Microphone access failed."
    echo "    Check Termux microphone permissions in Android Settings."
    exit 1
fi

rm -f "$ROOT_DIR/.mic-test.wav"

echo "[+] Microphone access granted."
echo
echo "[+] Termux setup finished."

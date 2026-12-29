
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


echo "[*] Checking Termux:API availability..."

if ! command -v termux-microphone-record >/dev/null 2>&1; then
    echo
    echo "[!] Termux:API backend is unavailable."
    echo "Install the official Android companion app:"
    echo "$API_URL"
    exit 1
fi

if ! pm path com.termux.api >/dev/null 2>&1; then
    echo
    echo "[!] Termux:API Android app is not installed."
    echo "Install it from:"
    echo "$API_URL"
    exit 1
fi

echo "[+] Termux:API detected."

echo "[*] Requesting microphone permission..."

MIC_OUTPUT="$(
    termux-microphone-record -d 3 -f "$ROOT_DIR/.mic-test.wav" 2>&1
)" || {
    echo "$MIC_OUTPUT"

    echo
    echo "[!] Microphone permission or recording failed."
    echo "Grant microphone access to Termux in Android Settings."
    exit 1
}

rm -f "$ROOT_DIR/.mic-test.wav"

echo "[+] Microphone access granted."
echo
echo "[+] Termux setup finished."

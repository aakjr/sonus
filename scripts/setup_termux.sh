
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

API_PACKAGES="$(
    LD_LIBRARY_PATH= LD_PRELOAD= PATH=/system/bin \
    /system/bin/pm list packages -u --user 0 2>/dev/null </dev/null || true
)"

if ! printf '%s\n' "$API_PACKAGES" | grep -qx 'package:com.termux.api'; then
    echo
    echo "[!] Termux:API Android app was not detected."
    echo "Install it from:"
    echo "$API_URL"
    am start -a android.intent.action.VIEW -d "$API_URL" >/dev/null 2>&1 || true
    exit 1
fi

echo "[+] Termux:API Android app detected."

echo "[*] Checking microphone permission..."

MIC_OUTPUT="$(
    termux-microphone-record \
        -d 1 \
        -f "$ROOT_DIR/.mic-test.wav" 2>&1 || true
)"

if printf '%s' "$MIC_OUTPUT" | grep -q 'android.permission.RECORD_AUDIO'; then
    echo
    echo "[!] Microphone permission is required."
    echo "[*] Opening Termux:API app permissions..."

    am start \
        -a android.settings.APPLICATION_DETAILS_SETTINGS \
        -d package:com.termux.api >/dev/null 2>&1 || true

    echo
    echo "Grant Termux:API microphone permission."
    read -r -p "Press Enter after granting permission..."

    MIC_OUTPUT="$(
        termux-microphone-record \
            -d 1 \
            -f "$ROOT_DIR/.mic-test.wav" 2>&1 || true
    )"
fi

if printf '%s' "$MIC_OUTPUT" | grep -q '"error"'; then
    echo
    echo "[!] Microphone test failed:"
    echo "$MIC_OUTPUT"
    exit 1
fi

rm -f "$ROOT_DIR/.mic-test.wav"

echo "[+] Microphone access verified."
echo
echo "[+] Termux setup finished."

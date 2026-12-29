
#!/usr/bin/env bash

set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "================================"
echo "       SONUS INSTALLER"
echo "================================"

cd "$ROOT_DIR"

# ==========================================
# UPDATE FROM GITHUB
# ==========================================

if [ -d "$ROOT_DIR/.git" ]; then
    echo
    echo "[*] Existing Git installation detected."

    if ! command -v git >/dev/null 2>&1; then
        echo "[!] Git is required to update Sonus."
        exit 1
    fi

    if ! git remote get-url origin >/dev/null 2>&1; then
        echo "[!] No GitHub origin remote configured."
        exit 1
    fi

    CURRENT_BRANCH="$(git branch --show-current)"

    if [ "$CURRENT_BRANCH" != "main" ]; then
        echo "[!] Sonus must be on the main branch to update."
        echo "    Current branch: $CURRENT_BRANCH"
        exit 1
    fi

    if [ -n "$(git status --porcelain)" ]; then
        echo "[!] Local changes detected."
        echo "    Commit or stash your changes before updating."
        exit 1
    fi

    echo "[*] Checking GitHub for updates..."

    git pull --ff-only origin main

    echo "[+] Sonus is up to date."

else
    echo "[*] Git repository not detected."
    echo "    Skipping automatic update."
fi

# ==========================================
# PLATFORM DETECTION
# ==========================================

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
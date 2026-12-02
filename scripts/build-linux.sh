#!/usr/bin/env bash
set -euo pipefail

# Build / run Cosmic Byte BLITZ Pro natively on Linux
# Requires: Node.js (v16/v18 recommended for Electron 13 native builds), npm, python3, libudev-dev, libusb-1.0-0-dev

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LINUX_BUILD_DIR="$REPO_ROOT/build/linux-app"

echo "==> Preparing Linux build workspace at $LINUX_BUILD_DIR"
rm -rf "$LINUX_BUILD_DIR"
mkdir -p "$LINUX_BUILD_DIR"

cp -r "$REPO_ROOT/app/dist" "$LINUX_BUILD_DIR/dist"

cat > "$LINUX_BUILD_DIR/package.json" <<'EOF'
{
  "name": "cosmic_byte_blitz_app",
  "version": "1.1.0",
  "description": "Cosmic Byte BLITZ Pro Controller Utility (Linux Build)",
  "main": "./dist/electron/main.js",
  "dependencies": {
    "aliyun-sdk": "^1.12.4",
    "axios": "^0.18.0",
    "electron-log": "^4.3.5",
    "electron-promise-ipc": "^2.2.1",
    "electron-updater": "^4.3.9",
    "ffi-napi": "^3.1.0",
    "js-event-bus": "^1.0.3",
    "md5": "^2.3.0",
    "node-hid": "^2.1.1",
    "nodejs-file-downloader": "^4.9.3",
    "ref-array-napi": "1.2.1",
    "usb-detection": "^4.10.0",
    "vue": "^2.5.16",
    "vue-electron": "^1.0.6",
    "vue-i18n": "^8.22.2",
    "vue-router": "^3.0.1",
    "vuedraggable": "^2.24.3",
    "vuex": "^3.0.1",
    "vuex-electron": "^1.0.0",
    "xinput-ffi": "^1.1.0"
  },
  "devDependencies": {
    "electron": "^13.1.2",
    "electron-rebuild": "^2.3.2"
  }
}
EOF

cd "$LINUX_BUILD_DIR"
echo "==> Installing dependencies and Electron 13..."
npm install

echo "==> Rebuilding native HID/USB modules for Electron..."
npx electron-rebuild -f -w node-hid,usb-detection,ffi-napi,ref-napi,ref-array-napi

echo ""
echo "Linux build ready!"
echo "Make sure udev rules are installed (see docs/99-cosmic-byte-blitz.rules), then launch with:"
echo "  cd \"$LINUX_BUILD_DIR\" && npx electron . --no-sandbox"

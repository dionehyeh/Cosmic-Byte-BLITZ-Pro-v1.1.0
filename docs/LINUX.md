# Linux Compatibility & Build Guide

## Overview

The **Cosmic Byte BLITZ** controller stores all profile settings (Driving Mode, gyro sensitivity curve, Hair Triggers, polling rate, turbo, deadzones, and button mappings) **directly in on-board controller flash memory**.

That means there are two distinct parts to Linux support:
1. **Using your configured controller on Linux / SteamOS**: **Works out of the box** — configure once (on Windows or via a native Linux build), and all hardware features (including Driving Mode, 1% gyro sensitivity, 1000Hz polling, and Hair Triggers) run natively on Linux/SteamOS with zero background software required.
2. **Running the Cosmic Byte BLITZ Pro configurator app on Linux**: Requires a **native Linux Electron build** (because the Windows `.exe` release bundles 32-bit Windows `.node` native addons).

---

## Feature Compatibility Matrix (on Linux)

| Feature | Status on Native Linux Build | Notes |
| :--- | :--- | :--- |
| **USB HID Config (`node-hid`)** | Supported | Uses `hidraw` for Wired (`0281:0080`) & 2.4GHz Dongle (`0281:0112`, UsagePage `0xFFF0`), requires udev rules |
| **Gyro Driving Mode & 1% Sensitivity** | Supported | Flashed directly to controller profile bytes `41..50` over HID |
| **Sticks, Triggers & Hair Triggers** | Supported | Flashed over HID |
| **Polling Rate (`250/500/1000Hz`) & ABXY Swap** | Supported | Flashed over HID |
| **Hardware Turbo Matrix & JSON Export/Import** | Supported | Flashed over HID |
| **Vibration Motor Test** | Supported | Sent as HID output report (`[5, 1, 0, 0, right, left]`) |
| **XInput Auto-Enter App Mode (`XInputUtil_x86.dll`)** | Windows-only | Wrapped in `try/catch` in `main.js`; skipped safely on Linux (use controller hotkey if needed to enter config mode) |
| **Firmware DFU Flashing (`jl_firmware_upgrade_x86.dll`)** | Windows-only | Uses JieLi x86 DLL + `wmic`/PowerShell disk detection; disabled on Linux |

> **Why not Wine/Proton for the Windows `.exe`?**
> While the Electron UI can launch under Wine (often needing `--disable-gpu`), `node-hid` vendor-defined `UsagePage 0xFFF0` (`65520`) enumeration is frequently unreliable through Wine's HID translation layer. A native Linux Electron build talking directly to `/dev/hidraw*` is strongly recommended.

---

## Step 1: Install udev Rules (Required for Non-Root HID Access)

Install [99-cosmic-byte-blitz.rules](99-cosmic-byte-blitz.rules) so your Linux user has read/write access to the controller's `hidraw` interface:

```bash
sudo cp docs/99-cosmic-byte-blitz.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger
```

Unplug and replug your controller or 2.4GHz wireless dongle afterward.

---

## Step 2: Native Linux Build Instructions

### Prerequisites
Install build headers needed by `node-hid` (`hidapi`) and `usb-detection`:

- **Ubuntu / Debian**:
  ```bash
  sudo apt update
  sudo apt install -y build-essential python3 libudev-dev libusb-1.0-0-dev libhidapi-dev
  ```
- **Arch / CachyOS / Manjaro**:
  ```bash
  sudo pacman -S --needed base-devel python libusb hidapi systemd-libs
  ```
- **Fedora**:
  ```bash
  sudo dnf install -y gcc-c++ make python3 systemd-devel libusb1-devel hidapi-devel
  ```

> **Note on Node.js version**: Electron `13.1.2` uses an older V8/ABI (`NODE_MODULE_VERSION 89`) and `ffi-napi`/`usb-detection` compile most reliably with **Node.js 16 or 18** (via `nvm` or `fnm`).

### Build & Run

```bash
chmod +x scripts/build-linux.sh
./scripts/build-linux.sh
```

Then launch the app:

```bash
cd build/linux-app
npx electron . --no-sandbox
```

### Troubleshooting
- **GPU / Sandbox error on newer Linux kernels (unprivileged user namespaces)**: Launch with `--no-sandbox` (or `--disable-gpu --no-sandbox` on Wayland/headless setups).
- **Controller not detected in app**: Verify `/dev/hidraw*` permissions (`ls -l /dev/hidraw*`) and confirm the device is in **Wired** or **2.4GHz Dongle** mode (not Bluetooth Switch mode, which uses standard Nintendo Switch HID reports rather than `0xFFF0` config reports).
- **Optional AppImage / `.deb` packaging**: Inside `build/linux-app`, you can add `electron-builder` and run `npx electron-builder --linux AppImage` (remembering to keep `asarUnpack` for `node-hid`, `usb-detection`, and `ffi-napi`).

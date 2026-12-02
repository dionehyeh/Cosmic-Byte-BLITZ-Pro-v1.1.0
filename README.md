# Cosmic Byte BLITZ Pro

An enhanced controller utility mod & release suite for the **Cosmic Byte BLITZ Tri-Mode Controller (`T7`)**, unlocking hidden firmware features and adding precision gyro-to-stick tuning on top of the stock utility (`v0.0.9`).

## Features

### Motion / Gyro Enhancements (`/motion`)
- **Driving Mode (Steering Wheel)**: One-click mode that maps **Roll tilt -> Left Stick X-axis** (`MapSelection = false`, `ActiveAxis = Roll`, `MotionAxis = Horizontal Only`, `ActivateBehavior = Always On`) so tilting the controller like a steering wheel translates cleanly into steering input without vertical pitch interference.
- **Aim Mode (FPS)**: One-click preset mapping **Yaw + Pitch -> Right Stick** (`Aim`).
- **1-Unit Fractional Sensitivity Tuning (`10%` – `400%` / `0.10x` – `4.00x`)**:
  - `1%` (`0.01x`) slider resolution
  - `-1%` / `+1%` fine step buttons
  - Direct numeric `%` input box + `100%` reset button
  - Automatically drives the controller's hardware 2-point response curve (`OriginalData1/2`, `TargetData1/2`) in `Custom` mode (`ResponseLevel = 4`) so settings persist in controller memory.
- **Live Stick Readout & Curve Drag Fix**: Fixed `MotionSensitiveEditor` drag coordinates (`getBoundingClientRect()` + integer rounding) and added live `X% / Y%` stick output telemetry.

### Triggers (`/triggers`)
- **Hardware Hair Trigger (Quick Trigger)**: Exposed the hidden firmware `EnableQuickTrigger_Left` and `EnableQuickTrigger_Right` toggles directly on the Left & Right Trigger panels.

### Advanced Hardware & Pro Suite (`/advanced`)
- **Polling Rate Switcher**: `250Hz`, `500Hz`, and `1000Hz` hardware report rate.
- **Switch ABXY Layout Swap**: Hardware `A↔B` and `X↔Y` swap (`ABXY_Switch_Enalbe`).
- **Power Controls**: `Raise-to-Wake` toggle and `Standby Auto-Sleep` (`Off` or `1–10 min`).
- **Hardware Turbo / Rapid-Fire Matrix**: Enable hardware Turbo per button (`A, B, X, Y, LB, RB, LT, RT, L4, R4, D-Pad`) with adjustable turbo rate (`10–255`).
- **One-Click Pro Presets**: `Driving Wheel`, `FPS Gyro Aim`, and `Fighting / D-Pad`.
- **Profile Backup (`.json`)**: Export and import full controller profiles.
- **Live Telemetry & Vibration Tester**: Live Left/Right Stick, LT/RT %, last key pressed, and Left/Right/Both motor vibration tests.

## Repository Structure

```text
cosmic-byte-blitz-pro/
├── app/dist/electron/
│   ├── blitz-pro-addons.js   # Readable Advanced UI & curve math module
│   ├── index.html            # Loads blitz-pro-addons.js before renderer.js
│   ├── main.js               # Patched Electron main process (Vuex Turbo & Full Profile sync)
│   ├── renderer.js           # Patched Vue renderer (Motion Driving Mode, 1% sens, Triggers, /advanced)
│   ├── fonts/                # App fonts
│   └── static/               # UI assets & generated Advanced.png menu icon
├── patches/
│   └── apply-patches.py      # Deterministic patch script over stock v0.0.9 bundles
├── scripts/
│   ├── pack-asar.py          # Packs app/ + installed node_modules into build/app.asar
│   ├── install-local.ps1     # Backs up app.asar.bak and installs patched app.asar locally
│   ├── build-release.ps1     # Builds portable folder and standalone release .exe
│   └── build-linux.sh        # Builds native Linux Electron app + rebuilds HID addons
├── docs/
│   ├── LINUX.md              # Linux compatibility matrix, udev rules, and build guide
│   └── 99-cosmic-byte-blitz.rules
├── LICENSE
├── CHANGELOG.md
└── package.json
```

## Building & Installing (Windows)

> **Prerequisite**: Have the stock **Cosmic Byte BLITZ Controller** app installed (provides the Electron ia32 runtime & native `node-hid`/`ffi-napi` binaries), Python 3.9+, and 7-Zip (`7z.exe` + `7z.sfx`) for creating the standalone `.exe`.

1. **Patch your local installed app** (automatically creates `app.asar.bak`):
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/install-local.ps1
   ```
2. **Build standalone release folder & `.exe`** (outputs to `release/`):
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/build-release.ps1
   ```

## Linux Compatibility & Build

- **Controller Usage on Linux / SteamOS**: All settings (Driving Mode, 1% gyro sensitivity, Hair Triggers, 1000Hz polling, Hardware Turbo, deadzones) are saved **on-board in controller flash memory** and work natively on Linux with zero background software.
- **Running the Configurator on Linux**: Requires a **native Linux Electron build** with `udev` permissions for `/dev/hidraw*` (`VID 0x0281`, `PID 0x0080` / `0x0112`). USB HID configuration works over `hidraw`; Windows-only DFU firmware flashing (`jl_firmware_upgrade_x86.dll`) and XInput polling (`XInputUtil_x86.dll`) are gracefully skipped.

See the full guide in [docs/LINUX.md](docs/LINUX.md):

```bash
sudo cp docs/99-cosmic-byte-blitz.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules && sudo udevadm trigger
chmod +x scripts/build-linux.sh
./scripts/build-linux.sh
cd build/linux-app && npx electron . --no-sandbox
```

## License

Custom code, patches, UI modules, and build scripts in this repository are released under the [MIT License](LICENSE).

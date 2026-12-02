# Cosmic Byte BLITZ Pro

A focused enhancement for the **Cosmic Byte BLITZ Tri-Mode Controller (`T7`)** desktop utility, adding fractional gyro-to-stick sensitivity tuning (`0%`–`400%`), **Driving Mode**, and **900° Wheel Mode** saved directly to on-board controller memory.

## Features

### Motion / Gyro Enhancements (`/motion`)
- **Fractional Gyro Sensitivity Slider (`0%` – `400%`, `1%` / `0.01x` steps)**:
  - Fine-grained `step="1"` slider from `0%` (`0.00x`) to `400%` (`4.00x`).
  - `-` / `+` (`1%`) fine-adjustment buttons and a `100%` reset button.
  - Live `%` and `x` multiplier readout (e.g., `137% (1.37x)`).
  - Drives the controller's hardware 2-point response curve (`OriginalData1/2`, `TargetData1/2`) in `Custom` mode (`ResponseLevel = 4`) so settings persist in controller flash memory.
- **Driving Mode** *(1-click preset)*:
  - Maps **Roll tilt -> Left Stick Horizontal (X-axis)** (`MapSelection = false`, `ActiveAxis = Roll`, `MotionAxis = Horizontal Only`, `ActivateBehavior = Always On`) with a `100%` linear curve and `5%` anti-deadzone for responsive steering.
- **900° Wheel Mode** *(1-click preset)*:
  - Uses the **Roll -> Left Stick X-axis (Always On)** steering mapping with a progressive wide-sweep curve (`(128, 22) -> (255, 56)`, `44%` / `0.44x`, `4%` anti-deadzone) for smooth center precision on straights and wide lock-to-lock steering control—still tunable in `1%` steps via the fractional slider.
- **Aim Mode** *(1-click preset)*:
  - Switches back to **Yaw + Pitch -> Right Stick** (`MapSelection = true`, `100%` Default curve) for FPS aiming.
- **Live Stick Readout & Curve Drag Fix**:
  - Live `X% / Y%` stick deflection telemetry below the `Steer / Aim` switch.
  - Fixed `MotionSensitiveEditor` drag coordinates (`getBoundingClientRect()` + integer rounding) and added a live `%` badge next to **Anti-Deadzone**.

## Repository Structure

```text
cosmic-byte-blitz-pro/
├── app/dist/electron/
│   ├── index.html            # Renderer entry
│   ├── main.js               # Stock Electron main process (HID/profile codec)
│   ├── renderer.js           # Patched Vue renderer (/motion enhancements)
│   ├── fonts/                # App fonts
│   └── static/               # UI assets
├── patches/
│   └── apply-patches.py      # Deterministic patch script over stock v0.0.9 renderer.js
├── scripts/
│   ├── pack-asar.py          # Packs app/ + installed node_modules into build/app.asar
│   ├── install-local.ps1     # Backs up app.asar.bak and installs patched app.asar locally
│   ├── build-release.ps1     # Builds portable folder, .zip, and standalone release .exe
│   └── build-linux.sh        # Builds native Linux Electron app + rebuilds HID addons
├── docs/
│   ├── LINUX.md              # Linux compatibility matrix, udev rules, and build guide
│   └── 99-cosmic-byte-blitz.rules
├── LICENSE
├── CHANGELOG.md
└── package.json
```

## Building & Installing (Windows)

> **Prerequisite**: Have the stock **Cosmic Byte BLITZ Controller** app installed (provides the Electron ia32 runtime & native `node-hid` binaries), Python 3.9+, and 7-Zip (`7z.exe` + `7z.sfx`) for creating the standalone `.exe`.

1. **Patch your local installed app** (automatically creates `app.asar.bak`):
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/install-local.ps1
   ```
2. **Build standalone release folder, `.zip` & `.exe`** (outputs to `release/`):
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/build-release.ps1
   ```

## Linux Compatibility & Build

- **Controller Usage on Linux / SteamOS**: All settings (`0–400%` gyro sensitivity, Driving Mode, 900° Wheel Mode, deadzones, mappings) are saved **on-board in controller flash memory** and work natively on Linux with zero background software.
- **Running the Configurator on Linux**: Requires a **native Linux Electron build** with `udev` permissions for `/dev/hidraw*` (`VID 0x0281`, `PID 0x0080` / `0x0112`). USB HID profile configuration works over `hidraw`; Windows-only DFU firmware flashing (`jl_firmware_upgrade_x86.dll`) and XInput polling (`XInputUtil_x86.dll`) are skipped safely.

See the full guide in [docs/LINUX.md](docs/LINUX.md):

```bash
sudo cp docs/99-cosmic-byte-blitz.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules && sudo udevadm trigger
chmod +x scripts/build-linux.sh
./scripts/build-linux.sh
cd build/linux-app && npx electron . --no-sandbox
```

## License

Custom patches and build tooling in this repository are released under the [MIT License](LICENSE).

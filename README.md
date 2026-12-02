# Cosmic Byte BLITZ Pro

A focused UI patch for the **Cosmic Byte BLITZ Tri-Mode Controller (`T7`)** desktop utility, adding a `0%–400%` (`1%` step) fractional gyro curve slider, **Driving Mode**, **Aim Mode**, and curve-editor fixes.

## Features

### Motion / Gyro Enhancements (`/motion`)
- **Fractional Gyro Sensitivity Slider (`0%` – `400%`, `1%` / `0.01x` steps)**:
  - Fine-grained `step="1"` slider from `0%` (`0.00x`) to `400%` (`4.00x`), `-` / `+` (`1%`) buttons, and a `100%` reset button.
  - Writes the 2-point response curve (`OriginalData1/2`, `TargetData1/2`) in `Custom` mode (`ResponseLevel = 4`) to the controller's 10-byte `MotionConfig` packet.
- **Driving Mode** *(1-click preset)*:
  - Correctly sets `MapSelection = false` (**Left Stick / Steer**), `ActiveAxis = 1` (**Roll** — tilting the controller like a steering wheel), `MotionAxis = 2` (**Horizontal Left/Right ONLY** — note: in the stock `T7` protocol `MotionAxis = 1` is Vertical Up/Down), `ActivateBehavior = 2` (**Always On**), and `ResponseLevel = 3` (**Smooth**).
- **Aim Mode** *(1-click preset)*:
  - Switches back to **Yaw + Pitch -> Right Stick** (`MapSelection = true`, `ActiveAxis = 0`, `MotionAxis = 0`, `ResponseLevel = 2`).
- **Live Stick Readout & Curve Drag Fix**:
  - Live `X% / Y%` stick deflection telemetry below the `Steer / Aim` switch.
  - Fixed `MotionSensitiveEditor` drag coordinates (`getBoundingClientRect()` + integer rounding) and added a live `%` badge next to **Anti-Deadzone**.

## Firmware Findings & Hardware Limits (`IG01EJC02_C8_Dv` v2.2.0)

After inspecting the app's HID protocol (`main.js` `lt` codec) and hardware behaviour on the controller:

1. **Axis Encoding Bug in Stock Protocol**:
   - In `main.js` `o(e)` and `MotionIndicator_Axis`:
     - `MotionAxis = 0` -> Both X & Y
     - `MotionAxis = 1` -> **Vertical (Up/Down) ONLY** (`bit 5 = 1, bit 6 = 0`)
     - `MotionAxis = 2` -> **Horizontal (Left/Right) ONLY** (`bit 5 = 0, bit 6 = 1`)
   - Note also that the stock UI labels `Motion Axis` and `Active Axis` are visually swapped relative to their property names.
2. **Why `Steer` Mode Hits Max Early & Cannot Do True 900° Wheel Rotation**:
   - The controller's `MotionConfig` packet (`SensorPacketLength: 10`, profile bytes `41..50`) has **no rotation-angle / 900° degree parameter**, and in Wired/2.4GHz XInput mode (`0281:0080` / `0281:0112`) the controller does **not** stream raw 6-axis IMU bytes over USB HID (`pe()` only receives sticks, triggers, and buttons).
   - All gyro-to-stick conversion runs inside the closed-source JieLi `.ufw` firmware (`IG01EJC02_C8_Dv`). In **Steer (`MapSelection = false`)** mode, the firmware saturates Left Stick steering at a small tilt angle (~5–15°) and **does not linearly attenuate max steering angle down via `ResponseLevel = 4` (`TargetData2`)**—whereas `ResponseLevel = 3` (`Smooth`) is the softest built-in firmware curve.
   - **How to get real 900° (±450°) steering wheel rotation**: True multi-turn 900° steering requires integrating raw gyroscope angular velocity over time, which cannot be done in XInput Dongle firmware. To achieve real 900° steering on PC, pair the controller in **Bluetooth Switch Pro mode** (`VID 057E / PID 2009`, which streams raw 6-axis gyro/accel IMU data) and map gyro-to-steering via **Steam Input** or **DS4Windows / reWASD**.

## Repository Structure

```text
cosmic-byte-blitz-pro/
├── app/dist/electron/
│   ├── index.html            # Stock renderer entry
│   ├── main.js               # Stock Electron main process (HID/profile codec)
│   ├── renderer.js           # Patched Vue renderer (/motion fixes & presets)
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

1. **Patch your local installed app** (automatically creates `app.asar.bak`):
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/install-local.ps1
   ```
2. **Build standalone release folder, `.zip` & `.exe`** (outputs to `release/`):
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/build-release.ps1
   ```

## Linux Compatibility & Build

See [docs/LINUX.md](docs/LINUX.md) for `udev` rules and native Linux Electron build instructions.

## License

Custom patches and build tooling in this repository are released under the [MIT License](LICENSE).

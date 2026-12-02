# Changelog

## v1.1.0 (2026-12-02)
- **Driving Mode (Steering Wheel)**: One-click preset on `/motion` that locks gyro to **Roll axis -> Left Stick Horizontal (X)** with **Always On** activation and 5% anti-deadzone for racing/driving games.
- **Fractional 1-Unit Gyro Sensitivity (`10%` – `400%`, step `1%` / `0.01x`)**: Replaced 5% steps with 1% fine slider steps, `-1%` / `+1%` buttons, and an exact numeric input box.
- **Live Stick Output Readout**: Real-time `X% / Y%` stick coordinates displayed directly on `/motion`.
- **Triggers Hair Trigger (Quick Trigger) UI**: Exposed firmware-backed `EnableQuickTrigger_Left` & `EnableQuickTrigger_Right` switches on `/triggers`.
- **New `Advanced` Tab (`/advanced`)**:
  - **Polling Rate Switcher**: `250Hz`, `500Hz`, and `1000Hz` hardware report rate.
  - **Switch ABXY Layout Swap**: Swap `A↔B` and `X↔Y` in controller firmware.
  - **Raise-to-Wake & Standby Auto-Sleep (`Off` / `1–10 min`)**.
  - **Hardware Turbo Matrix & Speed**: Per-button rapid-fire (`A/B/X/Y/LB/RB/LT/RT/L4/R4/D-Pad`) with adjustable turbo rate (`10–255`).
  - **One-Click Pro Presets**: `Driving Wheel`, `FPS Gyro Aim`, and `Fighting / D-Pad`.
  - **Profile Export / Import (`.json`)**: Back up, share, and flash full controller profiles.
  - **Live Telemetry & Vibration Tester**: Real-time LS/RS/LT/RT/key monitor and Left/Right/Both motor test buttons.

## v1.0.0 (2026-12-02)
- Initial gyro-to-stick sensitivity modifier (`20%–400%`) and `MotionSensitiveEditor` drag coordinate + rounding fix.

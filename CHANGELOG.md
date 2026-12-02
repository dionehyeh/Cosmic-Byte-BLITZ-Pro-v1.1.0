# Changelog

## v1.2.1 (2026-12-02)
- **Fixed Driving Mode Axis (`MotionAxis = 2`)**: Fixed a protocol bug where `MotionAxis = 1` locked gyro output to **Vertical (Up/Down)** instead of **Horizontal (Left/Right)** (`MotionAxis = 2`, byte `0x45`). Driving Mode now sets `Roll -> Left Stick Left/Right`, `Always On`, and `Smooth` (`ResponseLevel = 3`).
- **Removed Fake `900° Wheel` Preset & Documented Firmware Limits**: Removed the `900° Wheel` button after hardware testing & protocol inspection confirmed the Blitz `T7` firmware (`IG01EJC02_C8_Dv` v2.2.0) has no 900° angle parameter, does not stream raw IMU bytes in XInput/Dongle mode, and ignores `TargetData2` attenuation in firmware `Steer` mode. Added documentation on using **Switch Pro Bluetooth mode + Steam Input/DS4Windows** for true 900° steering.

## v1.2.0 (2026-12-02) *(Superseded)*
- Focused UI cleanup and `0%–400%` fractional slider (contained `MotionAxis = 1` Up/Down bug).

## v1.1.0 (2026-12-02) *(Superseded)*
- Initial Driving Mode and feature additions.

# ESPHome devices

These are standalone ESPHome configurations. Updating this directory does
not flash devices. Keep `components/bm8563` alongside the two timer camera
configurations for their local RTC integration.

## Local setup

From this directory, copy `secrets.yaml.example` to `secrets.yaml` and fill in
the entries referenced by the device you want to build. Use the existing
device credentials for OTA updates and Home Assistant pairing. Git ignores
the local secrets file and the ESPHome build directory.

Validate a configuration with `esphome config cat-feeder-scale.yaml`.
Use `esphome compile cat-feeder-scale.yaml` to build without uploading.

## Device names

Check the configured node name before uploading. The original filenames
do not always match the device names.

| File | ESPHome node |
| --- | --- |
| `cat-feeder-scale.yaml` | `cat_feeder_scale_atom` |
| `dishwasher-led.yaml` | `breaker-panel-led` |
| `gas-heater-cam.yaml` | `study-room-cam` |
| `study-room-cam.yaml` | `study-room-cam` |
| `lpg-timer-camera.yaml` | `lpg-timercamera` |
| `m5stack-timer-cam.yaml` | `gas-cam` |

Both study-room camera configurations target the same hostname.
Verify the physical device before choosing between them.

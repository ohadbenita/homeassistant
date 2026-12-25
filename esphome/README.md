# ESPHome devices

These are standalone ESPHome configurations. Updating this directory does
not flash devices. Keep `components/bm8563` alongside the two timer camera
configurations for their local RTC integration.

## Restore device credentials

`secrets.enc.yaml` contains SOPS-encrypted values. The age private key is
in 1Password under **Employee → Home Assistant ESPHome age key → password**.
Keep that item available for recovery, including older Git revisions.

Install SOPS and the 1Password CLI, unlock the account containing the
Employee vault, then run the following from the repository root.

```sh
./esphome/restore-secrets.sh
```

The script pipes the private key to SOPS and creates a local, owner-only
`esphome/secrets.yaml`. It refuses to overwrite an existing file. Git ignores
the plaintext and temporary files. Only run this on a trusted checkout.

The encrypted file covers 26 of the 28 entries in `secrets.yaml.example`.
The original `m5stack-timer-cam.yaml` also needs `wifi_iot_ssid` and
`device_password`. Supply those locally before building that device.

## Validate and build

From the `esphome` directory, run the following for the feeder.

```sh
esphome config cat-feeder-scale.yaml
esphome compile cat-feeder-scale.yaml
```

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

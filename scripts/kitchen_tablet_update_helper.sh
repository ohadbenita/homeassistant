#!/bin/sh
# launchd restarts this watcher after the selected USB device disconnects.
set -eu

adb=${1:?Pass the absolute path to adb}
serial=${2:?Pass the kitchen tablet USB serial}
"$adb" -s "$serial" wait-for-usb-device

# The provider may still be starting after a reboot. Let launchd retry if
# the bundled startup script did not confirm that the helper is ready.
if ! "$adb" -s "$serial" shell 'content read --uri content://me.jxl.kiosk_satellite.update-helper/start | sh' |
    grep -Eq '^Kiosk Satellite update helper (started\.|is already running\.)'; then
    exit 1
fi

exec "$adb" -s "$serial" wait-for-usb-disconnect

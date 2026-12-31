# Beelink and Raspberry Pi maintenance

Both hosts run APT updates at **03:00 Israel time**. Each host runs its own systemd units and sends results to Uptime Kuma on the Beelink. Home Assistant configuration sync does not install these jobs. Container image updates are managed separately.

## Uptime Kuma alerts

All three push monitors are under **Admin / platform** and use **Telegram - Infra Alerts**. A failed check sends a down report immediately. If reports stop, Kuma uses the timeout below.

| Monitor | Expected report | Missing report timeout |
| --- | --- | --- |
| Beelink - Daily APT updates | After the daily run | 26 hours |
| OpenCUPS Raspberry Pi - Daily APT updates | After the daily run | 26 hours |
| OpenCUPS Raspberry Pi - Undervoltage | Every 30 seconds | 2 minutes |

Check the latest heartbeat message and timestamp first. A missing report can mean the host, network or push endpoint was unavailable. Kuma cannot deliver alerts while its own host is offline. If only the printer service group is down, follow the [OpenCUPS checks](./opencups.md).

## Daily package updates

The persistent `daily-apt-maintenance.timer` uses `OnCalendar=*-*-* 03:00:00 Asia/Jerusalem`. It catches up after a missed run when the timer starts. The Beelink uses Israel time. The Pi uses Europe/London, so its timer listing shows the local equivalent.

The service runs `/usr/local/sbin/daily-apt-maintenance`. It refreshes package indexes, runs a noninteractive upgrade allowing new dependencies and forbidding removals, then checks APT consistency and runs `dpkg --audit`. Packages requiring removals can remain pending. Services may restart, including Docker and Kuma. The script tries to restore previously active media-stack, uhg-vm and CUPS services. It reports a pending reboot if flagged and never reboots the host.

On the Pi, active undervoltage or an invalid voltage reading before or after the index refresh defers the run. A busy or unreadable active CUPS queue also defers installation. Deferrals report down. The next automatic attempt is the next scheduled run.

### Investigate a failed or missing update

Run these on the affected host. Match the phase in the alert to the service journal. An inactive oneshot service between runs is normal.

```sh
systemctl list-timers --all daily-apt-maintenance.timer
systemctl show daily-apt-maintenance.service -p Result -p ExecMainExitTimestamp
sudo journalctl -u daily-apt-maintenance.service --since '2 days ago' --no-pager
sudo dpkg --audit
sudo apt-get -s --no-remove --with-new-pkgs upgrade
```

The last command simulates the upgrade without reporting to Kuma. The installed script's `--test` option sends a green setup heartbeat even though it installs nothing. Avoid using it to clear an incident.

After resolving the cause, check the Pi queue with `lpstat -o` and choose a time when service restarts are acceptable. To perform a real retry, run `sudo systemctl start daily-apt-maintenance.service`. Verify the journal and a fresh **APT upgrade completed** heartbeat.

## Pi undervoltage

The `pi-voltage.timer` starts 45 seconds after boot. Every 30 seconds, `pi-voltage.service` runs `/usr/local/sbin/pi-voltage`. It checks the current undervoltage bit (`0x1`), the first observation of the historical bit (`0x10000`) and new kernel voltage events from the last three minutes. State in `/run/pi-voltage/state` prevents the same historical event from continuously reopening an alert.

```sh
vcgencmd get_throttled
sudo journalctl -k -b -g '[Uu]nder-?voltage detected'
systemctl list-timers --all pi-voltage.timer
sudo journalctl -u pi-voltage.service -n 20 --no-pager
```

For active undervoltage, inspect the supply and cable. For a read failure, check the service journal and the output of `vcgencmd get_throttled`. After a voltage event, allow two stable minutes and confirm a fresh healthy report. Historical flags can remain set until reboot.

## Rebuilding a host

Privately back up the scripts, matching service and timer files in `/etc/systemd/system/`, and the host-specific curl configuration. Each host has its own `/etc/daily-apt-push.conf`. The Pi also has `/etc/pi-voltage-push.conf`. Keep these files root-owned with mode 600. Their push URLs contain secret tokens. Never commit them or reuse another monitor's URL.

After restoring the files, run `sudo systemctl daemon-reload` and `sudo systemctl enable --now daily-apt-maintenance.timer`. On the Pi, also run `sudo systemctl enable --now pi-voltage.timer`. Check the next scheduled times and confirm new heartbeats in Kuma.

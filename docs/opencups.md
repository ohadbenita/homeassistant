# OpenCUPS print server and Wi-Fi recovery

The Raspberry Pi 3 Model B+ runs CUPS and handles Wi-Fi recovery locally. Uptime Kuma on the Beelink monitors it. Syncing Home Assistant does not install or change the Pi's network configuration.

For package failures or voltage warnings, see [daily updates and Uptime Kuma alerts](./host-maintenance.md). These monitors run independently of the OpenCUPS service group.

## When “Child inaccessible” appears

1. Open **OpenCUPS - Service health** in Uptime Kuma. Check **OpenCUPS - Raspberry Pi** (HTTP response and keyword) and **OpenCUPS - TCP 631** (port connectivity). Either can bring down the group.
2. Find the CUPS print server in UniFi Clients. Check its reserved address, last association, roaming events and any AP updates. Compare timestamps in the same time zone. The Pi logged in UTC during the December incident.
3. From the Mac, set `PI_HOST` to the reserved address and `PI_USER` to the Pi login. Use the Mac's existing SSH key.

   ```sh
   curl --max-time 5 -sS -o /dev/null -w '%{http_code}\n' "http://${PI_HOST}:631/"
   ssh "${PI_USER}@${PI_HOST}"
   ```

4. If both checks fail with host unreachable, inspect Wi-Fi and power first. If SSH works but the web check fails, inspect CUPS and the print queue before restarting anything.

   ```sh
   lpstat -r
   lpstat -o
   systemctl is-active cups NetworkManager opencups-wifi.timer
   systemctl list-timers opencups-wifi.timer
   sudo journalctl -u cups -u NetworkManager -u opencups-wifi.service --since '30 minutes ago'
   sudo journalctl -k -b | grep -i voltage
   vcgencmd get_throttled
   ```

5. Confirm HTTP 200 and wait for both child checks and the group to turn green. A successful TCP connection alone does not confirm the CUPS page loaded.

## How recovery works

NetworkManager prefers the main Wi-Fi profile (priority 10), with autoconnect enabled, [unlimited retries](https://networkmanager.dev/docs/api/latest/settings-connection.html) (0) and Wi-Fi power saving disabled (2). UniFi reserves the address and allows roaming.

The systemd timer starts two minutes after boot and runs every minute. The script checks the LAN gateway and the Beelink over `wlan0`. Either response clears the failure count. An active alternate profile also clears the count and is left alone.

After three consecutive failed checks, the script reactivates the main profile with NetworkManager. It defers while print jobs are queued or the queue cannot be checked. It never reboots the Pi. The counter lives in `/run/opencups-wifi/failures` and resets on reboot.

Inspect the installed configuration on the Pi with these commands.

```sh
systemctl cat opencups-wifi.timer opencups-wifi.service
cat /usr/local/sbin/opencups-wifi
nmcli -f NAME,UUID,DEVICE connection show
sudo iw dev wlan0 get power_save
```

The service runs once per check, so an inactive service between checks is normal. The timer should stay active. To pause checks for maintenance, use `sudo systemctl stop opencups-wifi.timer`. Resume with `sudo systemctl enable --now opencups-wifi.timer`.

## Rebuild and access notes

Before replacing the card, back up the script, both units from `/etc/systemd/system/` and the CUPS configuration privately. On a replacement system, check the profile UUID and both LAN addresses in the script. A recreated profile can have a different UUID even with the same name.

With the main Wi-Fi profile active, verify its name before applying these settings. Restore the script as a root-owned executable and the units as root-owned files before enabling the timer.

```sh
profile=$(nmcli -g GENERAL.CONNECTION device show wlan0)
printf '%s\n' "$profile"
```

```sh
sudo nmcli connection modify "$profile" connection.autoconnect yes \
  connection.autoconnect-retries 0 connection.autoconnect-priority 10 \
  802-11-wireless.powersave 2
sudo iw dev wlan0 set power_save off
sudo systemctl daemon-reload
sudo systemctl enable --now opencups-wifi.timer
sudo systemctl start opencups-wifi.service
sudo journalctl -u opencups-wifi.service -n 10
```

SSH access was restored by adding the Mac's public key to the existing UID 1000 account. The one-time boot installer restored the original kernel command line. If access is lost again, verify the account locally and preserve existing entries in `~/.ssh/authorized_keys`. Keep the private key on the Mac.

## Incident on 31 December 2026

Both UniFi AP updates coincided with a disconnect. The Pi regained its DHCP lease at 17:15:25 Israel time, then became unreachable again. The kernel recorded repeated undervoltage during the incident and after reboot. The exact cause remains unresolved. Check the cable and [recommended 2.5 A micro-USB supply](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html) before attributing a recurrence solely to roaming.

SSH, scheduled checks, HTTP and both monitors passed after setup. Recovery and queue protection were tested with simulated failures. A live AP outage has yet to be tested.

After the charger was replaced, the Pi reported `0x0` throughout an APT simulation. The [undervoltage monitor](./host-maintenance.md#pi-undervoltage) now checks for recurring drops.

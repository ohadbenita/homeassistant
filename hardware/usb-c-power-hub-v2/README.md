# USB-C Power Hub V2

Ten independently controlled USB-C 5 V source ports on a 30-pin ESP32 DevKit shield. The board uses the same socket footprint and shield alignment as the Zat V2 boards.

Board outline: 240 × 190 mm. No enclosure is included.

![KiCad top-side board render](USB_C_Power_Hub_V2_preview.png)

## Power and control

- A USB-C PD sink requests 20 V at up to 3 A. The isolated VQE50W-Q24-S5 converter supplies the secondary 5 V rail.
- The input is PD-only: its USB 2.0 D+/D− pins are not connected, so legacy BC1.2/Apple-only chargers are unsupported. Use a USB-C PD charger that offers 20 V / 3 A; an 80 W label alone does not guarantee that profile.
- Each USB-C port has a TPS25810 source controller set for 5 V / 1.5 A and a normally open DPDT relay in its CC paths. The relay contacts are dry; the source controller enables VBUS only after Type-C attachment. These ports carry power only: no USB data, USB PD output, or voltages above 5 V.
- Two eFuses protect banks 1–5 and 6–10. A total-rail INA219 plus one monitor per bank report power to ESPHome.
- ESPHome exposes a 10–38 W `USB Power Budget` number and ten request switches in Home Assistant. It adds ports gradually, reserves 9.5 W before each addition, and sheds the highest numbered active port when the total budget or a 19 W bank limit is exceeded. A stale meter or fault turns ports off. The software budget is a load policy; the converter and eFuses are the hardware protection limits.
- The ESP32 is an external 30-pin DevKit with WROOM-32U and an antenna connector. The board powers DevKit VIN through an open solder jumper; open it before USB programming to avoid back-feed.

The budget sensor measures the complete 5 V system rail, including the ESP32 and relay overhead. Therefore USB output capacity is a little lower than the selected budget. Ten connected consumers are supported; ten consumers drawing 1.5 A simultaneously are not.

## Files

- `generate_design.py` is the SKiDL electrical source; it exports `netlist.json`, which drives the editable KiCad 4-layer PCB.
- `USB_C_Power_Hub_V2.ses` preserves the FreeRouting session used for the routed board.
- `USB_C_Power_Hub_V2.kicad_dru` adds JLCPCB plated-hole and via-hole clearances to KiCad DRC.
- `esphome/usb_c_power_hub.yaml`: firmware configuration; copy the matching keys from `secrets.example.yaml` into a local ignored `secrets.yaml` before compiling or flashing.
- `BOM.csv` and `ACCESSORIES.csv`: grouped parts and separately sourced modules. `fabrication/` contains Gerbers, drill files, JLCPCB assembly files, raw positions, and the fabrication archive.

## Build and validation

The design scripts use KiCad 10 `pcbnew` and SKiDL. Run them with the same pinned Docker images used for validation:

```sh
docker run --rm --platform linux/amd64 -v "$PWD:/work" -w /work kicad-skidl:10.0.8 python3 generate_design.py
docker run --rm --platform linux/amd64 -v "$PWD:/work" -w /work kicad/kicad:10.0.8 python3 generate_board.py
docker run --rm --platform linux/amd64 -v "$PWD:/work" -w /work kicad/kicad:10.0.8 python3 route_board.py import
docker run --rm --platform linux/amd64 -v "$PWD:/work" -w /work kicad/kicad:10.0.8 kicad-cli pcb drc --severity-all --output USB_C_Power_Hub_V2.drc.txt USB_C_Power_Hub_V2.kicad_pcb
```

`route_board.py export|import` exchanges a Specctra DSN/SES with FreeRouting. The committed session lets `import` reproduce the current route; `export` starts a new FreeRouting pass after a design change. The import step applies the verified CC2 escape and ground-plane connections, then removes four unused autorouter vias. Run `tools/package_fabrication.sh` after routing to refresh Gerbers, drills, the raw KiCad positions, the JLCPCB CPL, and the Gerber/drill archive. The CPL is checked against the assembly BOM; the USB-C connectors remain included even though their footprints also contain mechanical anchor pads.

KiCad 10.0.8 DRC reports zero violations and zero unconnected items on the routed board. The JLCPCB files are prepared for review and quotation; no order has been placed.

## JLCPCB target

Quote as a 4-layer, 1.6 mm FR-4 board with 1 oz copper. The smallest vias are 0.6 mm pads with 0.3 mm drills, giving a 0.15 mm annular ring. JLCPCB lists that ring as its absolute multilayer minimum and recommends 0.20 mm, so request DFM confirmation before ordering.

## Prototype boundary

The design is not a certified USB-C power product. Confirm the selected charger’s 20 V / 3 A PD profile, module pin geometry, thermal rise, current sharing, enclosure fit, and ESP32 DevKit pin mapping on a prototype before relying on it. The JLCPCB files are for review and quotation only; no order has been placed.

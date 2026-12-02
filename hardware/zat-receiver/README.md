# Zat LoRa receiver PCB

This top-level design is the preserved **V1** receiver. The smaller ESP32 DevKit shield is developed separately in [V2](v2/README.md); the two versions have independent fabrication files and cases.

Receiver carrier for Tomer's [Zat project](https://github.com/t0mer/Zat), designed by **ohadbenita**. The silkscreen credits Tomer and links to the project.

## Board contents

- ESP32-WROOM-32UE-N4 module (bare module, with an external Wi-Fi antenna connector; not a DevKit)
- 1×7 2.54 mm female socket for the separately installed DX-SMART DX-LR22-900T22D LoRa UART module
- USB-C power/programming port, CH340C USB-to-UART interface, RESET and BOOT buttons
- 3.3 V regulator, USB data-line protection, and LoRa supply decoupling

The LR22 plugs into the board's J2 female socket; solder a straight 1×7, 2.54 mm male header into the LR22's seven holes. Separate 50 Ω pigtails connect the LR22 SMA and ESP32-WROOM-32UE U.FL / I-PEX antenna connector to the case-mounted LoRa and Wi-Fi SMA bulkheads. Both external antennas screw onto connectors fixed to the case. The LR22, male header, pigtails, and antennas are separate accessories; see [`fabrication/ACCESSORIES.csv`](fabrication/ACCESSORIES.csv).

## Power and USB

Power the receiver through USB-C. With the board disconnected from power, bridge **JP1 pads 2–3** and leave pads 1–2 open. Never bridge both pairs. The receiver has no RJ12/P1 connector or P1 interface.

## LR22 connection

| LR22 module pin | Signal | ESP32 / board connection |
| --- | --- | --- |
| 1 | M0 | No connection |
| 2 | M1 | No connection |
| 3 | RXD (module input) | GPIO27 (ESP32 TX) |
| 4 | TXD (module output) | GPIO26 (ESP32 RX) |
| 5 | AUX | GPIO25 |
| 6 | VCC | `5V_SYS` from USB-C |
| 7 | GND | GND |

The LR22 UART is 3.3 V logic. Do not apply 5 V logic to its UART pins. The transmitter and receiver must use matching LR22 network/channel settings; choose an antenna for the configured frequency and the applicable local radio rules.

## Fabrication files

`fabrication/gerbers/` and `fabrication/drill/` contain the 2-layer, 86 × 65 mm board manufacturing files. `fabrication/BOM.csv` lists the board components; `fabrication/CPL_JLCPCB.csv` is the assembly placement file in JLCPCB's accepted format, and `positions.csv` preserves KiCad's original export.

Review the Gerbers in the selected manufacturer's viewer and check the final shipping quote before ordering. The LR22 module, SMA antennas, and Wi-Fi pigtail are not included in a bare-PCB order.

## 3D case

The editable enclosure, STLs, and previews are in [case/](case/README.md). The case has two Ø6.5 mm round SMA bulkhead openings, one for LoRa and one for Wi-Fi; both bulkhead connectors clamp to the wall with inside locknuts. The case is a prototype and needs a physical fit check, especially for the LR22 socket stack, connector/nut clearance, pigtail bend and length, USB-C cable reach, and lid retention.

## Validation status

KiCad 10.0.8 schematic ERC reports 0 violations. PCB DRC reports 0 violations and 0 unconnected pads; schematic parity reports 41 intentional no-connect pins, including the unused receiver power-select pad and ESP32 GPIO16. The CI STL check verifies the exported meshes are closed, consistently wound solids. These checks do not verify the socket/header fit, SMA seating, USB programming, power behavior, RF performance, pigtail routing, or enclosure fit on a physical prototype.

## References

- [Tomer's Zat repository](https://github.com/t0mer/Zat)
- [Espressif ESP32-WROOM-32E / 32UE datasheet](https://documentation.espressif.com/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.html)
- [DX-SMART DX-LR22-900T22D technical manual](https://www.szdx-smart.com/static/upload/2025/12/05/202512053256.pdf)

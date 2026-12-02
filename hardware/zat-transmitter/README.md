# Zat meter-side transmitter PCB

This top-level design is the preserved **V1** transmitter. The smaller ESP32 DevKit shield is developed separately in [V2](v2/README.md); the two versions have independent fabrication files and cases.

Prototype carrier for the Zat meter-side transmitter. Based on [Tomer's Zat project](https://github.com/t0mer/Zat); designed by **ohadbenita**. The same credits are printed on the board.

## Board contents

- ESP32-WROOM-32E-N4 module (bare module, not an ESP32 DevKit)
- 1×7 2.54 mm female socket for the separately purchased DX-SMART DX-LR22-900T22D LoRa UART module. Its on-module SMA connector is the LoRa antenna connection; the carrier has no separate coax RF trace.
- 6P6C RJ12 P1 socket, USB-C programming port, CH340C USB-to-UART interface, reset and boot buttons
- 3.3 V regulator, P1 data-request and data pull-up resistors, P1 and USB ESD / transient protection

## Power selection

JP1 selects the board's 5 V source. With the board disconnected from both the meter and USB, bridge **pads 1–2** to power it from P1, or **pads 2–3** to power it from USB-C. Leave the other pair open. **Never bridge both pairs.** The board silkscreen labels these positions.

The existing Zat wiring working from this Kaifa meter is useful evidence that the current assembly's load is supportable. It does not establish margin for this PCB: DSMR 5.0.2 specifies a 5 V P1 supply that remains at least 4.9 V at 250 mA.

The DX-LR22 manual reports 183–184 mA while transmitting at its default settings, leaving about 66 mA of that budget for the ESP32 and other loads. The current transmitter firmware sets the radio to 20 dBm and turns Wi-Fi off, but the resulting whole-board peak current has not been measured. Espressif's 500 mA figure is a recommended supply capability, not the module's measured average draw.

This PCB places two 100 µF capacitors at the LoRa module as its manual recommends. The same manual says 5 V or more guarantees full transmit power, while the P1 specification permits 4.9 V at 250 mA. **The assembled PCB has not been measured on the meter.** Before relying on P1 power, measure input current and observe the 5 V rail during cold plug-in, boot, and LoRa transmit; check for ESP32 brownouts, verify the rail stays in specification, and confirm the LoRa output at the loaded voltage. The design is a prototype until that test passes.

The SMAJ6.0A at the P1 input is a transient clamp; it is not a sustained over-voltage disconnect. This hobby design is not certified as a P1 companion device.

## Connections

### RJ12 P1 socket J1

Use the numbered pin positions in the schematic and J1 footprint; the footprint follows the connector manufacturer's top-view numbering. Viewed from the connector's front/contact side, pin 1 is the rightmost contact. Cable wire colors and orientation vary, so do not identify pins by color alone.

For JLCPCB assembly, the BOM uses the stocked [EVERCOM 5501-660101111 (C3097721)](https://jlcpcb.com/partdetail/EVERCOM-5501660101111/C3097721) as the equivalent for the Same Sky CRJ030-G-TH footprint. Its drawing shows the same 6P6C pin order and six Ø0.90 mm holes, with 12.00 mm stake-hole spacing. Its recommended stake holes are Ø2.30 mm; this board uses Ø2.36 mm holes, so verify plastic-stake retention on the first assembled sample. The jack's 12.2 × 14.5 mm face matches the case opening, so J1 routing and the opening stay as designed.

| Pin | P1 signal | Board connection |
| --- | --- | --- |
| 1 | +5 V | `P1_5V`, also through R1 (1 kΩ) to pin 2 |
| 2 | Data Request | Through R1 (1 kΩ) to pin 1 |
| 3 | Data GND | GND |
| 4 | Unused | No connection |
| 5 | Data | `P1_DATA` / ESP32 GPIO16 (RX2), with R2 (1 kΩ) pull-up to 3.3 V |
| 6 | Power GND | GND; common with pin 3 |

### DX-LR22 module J2

J2 is the 1×7 female socket footprint on this PCB. The BOM assigns JLCPCB part [MINTRON MTF185-107SY1 (C358721)](https://jlcpcb.com/partdetail/MINTRON-MTF185107SY1/C358721), a vertical through-hole socket with 2.54 mm pitch and 8.5 mm insulation height; JLCPCB lists it for wave-solder PCBA. The LR22 module is a separate part; solder a straight 1×7, 2.54 mm male pin header into its seven holes, then plug it into J2. The LR22 module, male header, and antenna are separate accessories; see `fabrication/ACCESSORIES.csv`.

| Module pin | Signal | ESP32 / board connection |
| --- | --- | --- |
| 1 | M0 | No connection |
| 2 | M1 | No connection |
| 3 | RXD (module input) | GPIO27 (ESP32 TX) |
| 4 | TXD (module output) | GPIO26 (ESP32 RX) |
| 5 | AUX | GPIO25 |
| 6 | VCC | `5V_SYS` |
| 7 | GND | GND |

The LR22 module's UART is 3.3 V logic. Do not feed its UART pins with 5 V logic.

## Manufacturing files

`fabrication/` contains the exported Gerbers, drill files, BOM, KiCad placement export, and `CPL_JLCPCB.csv` in JLCPCB's assembly format. The PCB is 100 × 85 mm, two layers. Check the chosen fabricator's limits and review the outputs before ordering.

## 3D case

The editable enclosure model, base and lid STLs, and board/case previews are in [case/](case/README.md). The case has a round 7 mm LoRa SMA opening, a 13.2 × 15.5 mm RJ12 body opening, USB-C access, and reset/boot access. The enclosure is a prototype and still needs a physical fit check.

## Validation status

KiCad 10.0.8 schematic ERC reports 0 violations and physical PCB DRC reports 0 violations and 0 unconnected items. PCB-to-schematic parity reports 40 intentional no-connect pins for unused symbol pins. The checks cover the authored schematic and PCB files; they do not validate the LR22 socket fit, male-header installation on the module, real P1 current/inrush, radio performance, USB programming, or enclosure fit. Those still require a physical prototype. Do not treat the exported package as production-qualified.

## References

- [Tomer's Zat repository](https://github.com/t0mer/Zat)
- [DX-SMART DX-LR22-900T22D technical manual](https://www.szdx-smart.com/static/upload/2025/12/05/202512053256.pdf)
- [Same Sky CRJ030-G-TH datasheet](https://jp.sameskydevices.com/product/resource/crj030-g-th.pdf)
- [Espressif ESP32-WROOM-32E datasheet](https://documentation.espressif.com/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.html)
- [Netbeheer Nederland DSMR 5.0.2 P1 companion standard](https://www.netbeheernederland.nl/sites/default/files/2024-02/dsmr_5.0.2_p1_companion_standard.pdf)
- [Littelfuse SMAJ series datasheet](https://www.littelfuse.com/assetdocs/tvs-diodes-smaj-datasheet?assetguid=13c2a823-03b8-4d1f-9ddc-9b44670aed9d)

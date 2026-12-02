# Zat transmitter shield V2

Compact plug-in shield for the Zat P1 transmitter. The original standalone-module board remains preserved as V1 in the parent directory. V2 is 75 × 61 mm (4,575 mm²), versus 100 × 85 mm (8,500 mm²) for V1.

## Board contents and connections

- Two 1×15 female sockets accept a 30-pin ESP32 DevKit. J3/J4 pad 1 is at the USB end; pin numbers and ESP32 silkscreen names are printed on the shield underside.
- J2 is a 1×7 female socket for the separately installed LR22 module. Its pin numbers and signal names are printed on the underside beside the row.
- J1 is the 6P6C P1 RJ12 socket. The P1 pin order and electrical mapping match the V1 design.
- P1 pin 1 powers the common `5V_SYS` rail, which feeds both DevKit VIN and LR22 VCC. The transmitter runs from the meter's P1 port; there is no separate USB power selection.
- For firmware upload, unplug the RJ12 cable from the meter before connecting USB-C to the DevKit. Unplug USB before reconnecting the meter. USB and P1 share the same rail and must not be connected at the same time.

| LR22 pin | Signal | Board connection |
| --- | --- | --- |
| 1 | M0 | No connection |
| 2 | M1 | No connection |
| 3 | RXD, module input | ESP32 GPIO27 / TX |
| 4 | TXD, module output | ESP32 GPIO26 / RX |
| 5 | AUX | ESP32 GPIO25 |
| 6 | VCC | `5V_SYS`, shared with DevKit VIN and powered from P1 pin 1 |
| 7 | GND | GND |

| RJ12 pin | P1 signal | Board connection |
| --- | --- | --- |
| 1 | +5 V | `5V_SYS`; powers DevKit VIN and LR22 VCC, and connects through R1 1 kΩ to pin 2 |
| 2 | Data Request | Through R1 to pin 1 |
| 3 | Data GND | GND |
| 4 | Unused | No connection |
| 5 | Data | ESP32 GPIO16 / RX2; R2 1 kΩ pull-up to 3.3 V |
| 6 | Power GND | GND |

The LR22 UART uses 3.3 V logic. Do not feed the UART pins with 5 V. The board has a LoRa bulkhead antenna opening in its case; connect J2's module SMA to the case bulkhead with the pigtail listed in `ACCESSORIES.csv`.

## Order files

`fabrication/gerbers/` and `fabrication/drill/` contain the two-layer production plots. `BOM.csv` records the board components. Upload `fabrication/BOM_JLCPCB.csv` with `fabrication/CPL_JLCPCB.csv` for assembly. The CPL places J3/J4 at the center of each 1×15 socket row (X=45 mm); the KiCad footprint origin is pad 1, so these X positions intentionally differ from `positions.csv`. The DevKit, LR22, antennas and case pigtail are separate accessories. The female through-hole sockets may require JLCPCB THT/wave-solder assembly or hand soldering; check the selected PCBA process before ordering.

On 2026-12-01 JLCPCB parsed the current Gerber as a 2-layer 75 × 61 mm board and saved a 5-board assembly draft. All 7 BOM part groups matched; the corrected CPL places both ESP32 socket rows at their pad centroids. The quote is **$58.09 total** (about **$11.62 per assembled board**) before shipping and tax, including the $4.00 bare-PCB subtotal. The quoted build time is 24 hours for the PCB plus 4–5 days for assembly. No order was placed; recheck stock, price and final DFM, especially the through-hole connectors, before ordering.

## Case

Editable source is [the shared V2 case model](../../zat-shield-case/Zat_Shield_V2_Case.scad). The TX case is 84.6 × 75.4 mm. It has a 6.5 mm round LoRa SMA bulkhead opening with an inside retaining nut, plus RJ12 and USB access. See [the case notes](../../zat-shield-case/README.md).

## Validation and limits

KiCad 10 ERC reports 0 violations; PCB DRC reports 0 violations and 0 unconnected items. The schematic-parity check reports only the 25 socket pads intentionally marked no-connect; these are unused ESP32 DevKit/LR22 pins, not unrouted PCB nets. P1 powers both the DevKit and LR22, so the assembled board's combined peak current still needs a meter test; the P1 standard's 250 mA rating and the LR22's transmit current do not prove this board has enough margin. STL lint confirms both case meshes are closed solids. Those checks do not establish that the specific DevKit, LR22, pigtail, connector nut, P1 supply current, RF link, or assembled case fits and works on hardware. Print and test one prototype before relying on it or ordering production quantity.

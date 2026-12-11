# Zat transmitter shield V2

Compact plug-in shield for the Zat P1 transmitter. The original standalone-module board remains preserved as V1 in the parent directory. V2 is 75 × 61 mm (4,575 mm²), versus 100 × 85 mm (8,500 mm²) for V1.

## Board contents and connections

- Two 1×15 female sockets accept a 30-pin ESP32 DevKit. J3/J4 pad 1 is at the USB end; pin numbers and ESP32 silkscreen names are printed on the shield underside.
- J2 is a 1×7 female socket for the separately installed LR22 module. Its pin numbers and signal names are printed on the underside beside the row.
- J1 is the 6P6C P1 RJ12 socket. Its first contact row is 4.4 mm from the board's front edge, placing the connector mouth about 0.4 mm inboard and facing outward. Its six pads follow the P1 connector pin assignment shown in the table below.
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

This assignment matches the pin numbers and signals in the [DSMR P1 Companion Standard v5.0.2, Table 5-1](https://www.netbeheernederland.nl/sites/default/files/2024-02/dsmr_5.0.2_p1_companion_standard.pdf#page=6). The RJ12 pad pattern follows the connector manufacturer's recommended PCB layout.

The LR22 UART uses 3.3 V logic. Do not feed the UART pins with 5 V. The board has a LoRa bulkhead antenna opening in its case; connect J2's module SMA to the case bulkhead with the pigtail listed in `ACCESSORIES.csv`.

## Order files

`fabrication/gerbers/` and `fabrication/drill/` contain the two-layer production plots. `BOM.csv` records the board components. Upload `fabrication/BOM_JLCPCB.csv` with `fabrication/CPL_JLCPCB.csv` for assembly. The CPL places J3/J4 at the center of each 1×15 socket row (X=45 mm); the KiCad footprint origin is pad 1, so these X positions intentionally differ from `positions.csv`. The DevKit, LR22, antennas and case pigtail are separate accessories. The female through-hole sockets may require JLCPCB THT/wave-solder assembly or hand soldering; check the selected PCBA process before ordering.

On 2026-12-01 JLCPCB parsed the previous Gerber revision as a 2-layer 75 × 61 mm board and saved a 5-board assembly draft. All 7 BOM part groups matched; the corrected CPL places both ESP32 socket rows at their pad centroids. The quote was **$58.09 total** (about **$11.62 per assembled board**) before shipping and tax, including the $4.00 bare-PCB subtotal. The quoted build time was 24 hours for the PCB plus 4–5 days for assembly. This revision changes J1 placement, so those quote and assembly results do not validate the updated production files. Recheck stock, price, placement preview, and final DFM before ordering.

## Case

Editable source is [the shared V2 case model](../../zat-shield-case/Zat_Shield_V2_Case.scad). The TX case is 84.6 × 75.4 mm. It has a 6.5 mm round LoRa SMA bulkhead opening with an inside retaining nut, plus RJ12 and USB access. See [the case notes](../../zat-shield-case/README.md).

## Validation and limits

KiCad 10.0.8 ERC reports 0 violations; PCB DRC reports 0 violations and 0 unconnected items. Schematic parity reports 25 intentionally unconnected pads, including J1 pin 4 and unused ESP32/LR22 pins. The P1 pad assignment is pin 1 = +5 V, 2 = Data Request, 3 = Data GND, 4 = no connect, 5 = Data, and 6 = Power GND. This is the correct connector pinout, but it does not make the circuit compliant with the DSMR P1 electrical requirements: the current design directly connects the P1 lines and supply to the transmitter and has no galvanic isolation. DSMR P1 v5.0.2 requires isolation from mains, including the +5 V line, and optocouplers on Data and Data Request. The combined DevKit/LR22 peak current also still needs to be measured against the meter's 250 mA continuous limit. These electrical items need resolution before a production release. KiCad checks and the case model do not prove physical connector fit or electrical operation; build and test a first article before ordering production quantity.

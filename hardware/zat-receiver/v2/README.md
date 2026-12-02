# Zat receiver shield V2

Compact plug-in shield for the Zat receiver. The original standalone-module board remains preserved as V1 in the parent directory. V2 is 56 × 61 mm (3,416 mm²), versus 86 × 65 mm (5,590 mm²) for V1.

## Board contents and connections

- Two 1×15 female sockets accept a 30-pin ESP32 DevKit. J1/J2 pad 1 is at the USB end; ESP32 pin numbers and silkscreen names are printed on the shield underside.
- J3 is a 1×7 female socket for the separately installed LR22 module. Its pin numbers and signal names are printed on the underside beside the row.
- Power the receiver from the DevKit USB-C port. The DevKit VIN pin supplies `5V_SYS` to the LR22 and local decoupling.
- There is no RJ12/P1 socket on the receiver.

| LR22 pin | Signal | Board connection |
| --- | --- | --- |
| 1 | M0 | No connection |
| 2 | M1 | No connection |
| 3 | RXD, module input | ESP32 GPIO27 / TX |
| 4 | TXD, module output | ESP32 GPIO26 / RX |
| 5 | AUX | ESP32 GPIO25 |
| 6 | VCC | `5V_SYS` from DevKit VIN |
| 7 | GND | GND |

The selected DevKit must use an ESP32-WROOM-32U module with its external U.FL/I-PEX antenna jack to use the Wi-Fi SMA port. The LR22 UART uses 3.3 V logic; do not feed its UART pins with 5 V.

## Two case-mounted antenna ports

The receiver case has two separate round **6.5 mm** bulkhead openings: the left wall is for LoRa and the rear wall is for Wi-Fi. Each uses a panel-mount SMA jack held by its locknut on the inside of the 2.4 mm case wall; the external antenna screws onto the outside connector. A coax pigtail connects the LoRa bulkhead to the LR22 SMA and the Wi-Fi bulkhead to the DevKit U.FL/I-PEX jack. Check the mating connectors and nut clearance against the actual modules before ordering pigtails. Use antennas matched to the configured radio frequencies and connector types.

## Order files

`fabrication/gerbers/` and `fabrication/drill/` contain the two-layer production plots. `BOM.csv` maps fitted parts to LCSC numbers; the DevKit, LR22, pigtails and antennas are listed separately in `ACCESSORIES.csv`. `fabrication/BOM_JLCPCB.csv` and `fabrication/CPL_JLCPCB.csv` are the JLCPCB assembly BOM and placement files. The CPL places J1/J2 at the center of each 1×15 socket row (X=28 mm); the KiCad footprint origin is pad 1, so these X positions intentionally differ from `positions.csv`. The female through-hole sockets may require JLCPCB THT/wave-solder assembly or hand soldering; check the selected PCBA process before ordering.

On 2026-12-01 JLCPCB parsed the current Gerber as a 2-layer 56 × 61 mm board and saved a 5-board assembly draft. All 4 BOM part groups matched, and the placement preview shows the ESP32 socket rows over their footprint rows. The quote is **$53.73 total** (about **$10.75 per assembled board**) before shipping and tax, including the $4.00 bare-PCB subtotal. The quoted build time is 24 hours for the PCB plus 4–5 days for assembly. No order was placed; recheck stock, price and final DFM, especially the through-hole connectors, before ordering.

## Case

Editable source is [the shared V2 case model](../../zat-shield-case/Zat_Shield_V2_Case.scad). The RX case is 65.6 × 75.4 mm and includes both 6.5 mm round SMA openings with flat seating faces for bulkhead locknuts. See [the case notes](../../zat-shield-case/README.md).

## Validation and limits

KiCad 10 ERC reports 0 violations; PCB DRC reports 0 violations and 0 unconnected items. The schematic-parity check reports 26 socket pads intentionally marked no-connect; they are unused ESP32 DevKit/LR22 pins, not unrouted PCB nets. STL lint confirms both case meshes are closed solids. These checks do not validate physical fit, SMA seating, U.FL mating, USB programming, power behavior, pigtail routing, radio performance or the actual DevKit outline. Print and test one prototype before relying on it or ordering production quantity.

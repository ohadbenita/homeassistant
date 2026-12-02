# Zat transmitter enclosure

The editable OpenSCAD model and printable STL shells are for the transmitter PCB in this directory. All dimensions are in millimetres.

| Item | Dimension / detail |
| --- | --- |
| PCB | 100 × 85 × 1.6 mm |
| Case outside | 109.4 × 96.4 × 28.4 mm |
| LR22 module | 35.6 × 18 × 3.2 mm, including shield |
| Lid screws | 4 × M2.5 self-tapping screws; 1.8 mm pilot holes |

The LR22 plugs into a 1×7 2.54 mm female socket; its SMA axis passes through a 7 mm round hole in the front wall. The RJ12 opening is centered on the connector body and provides 0.5 mm nominal clearance around the 12.2 × 14.5 mm body. USB-C has a right-side opening, and RESET/BOOT each have a 5 mm lid access hole.

This transmitter board exposes the LR22 LoRa SMA. Its ESP32-WROOM-32E uses the module's built-in Wi-Fi antenna; the case does not include a separate Wi-Fi SMA feedthrough.

The PCB has no mounting holes. Four base pads support it, case guides locate its edges, and four lid pads retain it with 0.4 mm vertical play. The case therefore needs no change to the PCB or its fabrication files.

## Files

- `Zat_Transmitter_Case.scad` — editable source; `part=1` selects the base and `part=2` selects the lid.
- `Zat_Transmitter_Case_Base.stl` and `Zat_Transmitter_Case_Lid.stl` — print-ready millimetre geometry.
- `Zat_Transmitter_Board_Preview.svg` and `.png` — KiCad front-layer board preview.
- `Zat_Transmitter_Case_Preview.png` — board in the base with the lid exploded to the side.

The previews use simplified component shapes. Board placement and the LR22 outline follow the PCB and its documented 35.6 × 18 × 3.2 mm dimensions. The 8.5 mm socket height and antenna body are geometry proxies, not vendor STEP models.

Export the STL parts with OpenSCAD:

```sh
openscad -D part=1 -o Zat_Transmitter_Case_Base.stl Zat_Transmitter_Case.scad
openscad -D part=2 -o Zat_Transmitter_Case_Lid.stl Zat_Transmitter_Case.scad
```

This is a prototype enclosure. Verify the actual socket and LR22 stack height, antenna seating, RJ12 cable insertion, USB-C plug reach, lid fit, and board retention on a physical print before relying on it or ordering a batch.

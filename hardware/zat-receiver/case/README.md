# Zat receiver enclosure

Editable OpenSCAD source and printable STL shells for the receiver PCB. Dimensions are in millimetres.

| Item | Dimension / detail |
| --- | --- |
| PCB | 86 × 65 × 1.6 mm |
| Case outside | 95.4 × 76.4 × 28.4 mm |
| LR22 module | 35.6 × 18 × 3.2 mm, including shield |
| LR22 socket | 1×7, 2.54 mm female socket; 8.5 mm proxy height |
| Lid screws | 4 × M2.5 self-tapping screws; 1.8 mm pilot holes |

The case has two Ø6.5 mm round SMA bulkhead openings: LoRa on the front wall and Wi-Fi on the rear wall. Each bulkhead is held by its locknut on the inside, so the external antennas screw onto connectors fixed to the case. Suggested pigtails are Siretta ASMA010X174S11 (LR22 SMA to LoRa bulkhead) and ASMG010X113S17 (ESP32 U.FL / I-PEX MHF-I to Wi-Fi bulkhead). There is no RJ12 opening. USB-C enters from the right; 5 mm holes expose RESET and BOOT.

The PCB has no mounting holes. Four base pads support it, edge guides locate it, and four lid pads retain it with 0.4 mm vertical play.

## Files

- `Zat_Receiver_Case.scad` — editable source; `part=1` selects the base and `part=2` selects the lid.
- `Zat_Receiver_Case_Base.stl` and `Zat_Receiver_Case_Lid.stl` — printable geometry.
- `Zat_Receiver_Board_Preview.svg` and `.png` — 2D KiCad copper, mask, and silkscreen previews; open the `.scad` file in OpenSCAD to inspect the editable enclosure model in 3D.

The previews use proxy shapes rather than vendor STEP models. The board outline was reduced to 86 × 65 mm by removing the unused P1 branch. Print one prototype and check the LR22 socket stack, both SMA bulkhead nut seats, pigtail connector orientation and bend radius, USB-C plug reach, buttons, lid fit, and board retention before ordering a batch. A printed 6.5 mm hole may need light reaming to fit the selected bulkhead.

Export the STL files with OpenSCAD:

```sh
openscad -D part=1 -o Zat_Receiver_Case_Base.stl Zat_Receiver_Case.scad
openscad -D part=2 -o Zat_Receiver_Case_Lid.stl Zat_Receiver_Case.scad
```

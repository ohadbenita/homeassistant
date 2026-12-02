# Zat shield V2 cases

`Zat_Shield_V2_Case.scad` generates the TX or RX case (`variant=1` for TX, `variant=0` for RX) and base or lid (`part=1` for base, `part=2` for lid). The checked-in STLs are in the matching transmitter/receiver V2 `case/` directories.

The receiver case has two round Ø6.5 mm SMA bulkhead holes: one on the left wall for LoRa and one on the rear wall for Wi-Fi. The TX case has the LoRa hole only. Each bulkhead passes through a flat 2.4 mm wall and clamps with its inside washer and nut; the outside antenna screws onto the fixed SMA jack. The case does not use printed threads. The accessory lists use Siretta's ASMA010X174S11 LoRa pigtail and ASMG010X113S17 Wi-Fi pigtail. Ream the printed hole as needed for the selected bulkhead and confirm nut clearance on a first print.

Export from the repository root with OpenSCAD:

```sh
openscad -D variant=0 -D part=1 -o hardware/zat-receiver/v2/case/Zat_Receiver_V2_Case_Base.stl hardware/zat-shield-case/Zat_Shield_V2_Case.scad
openscad -D variant=0 -D part=2 -o hardware/zat-receiver/v2/case/Zat_Receiver_V2_Case_Lid.stl hardware/zat-shield-case/Zat_Shield_V2_Case.scad
openscad -D variant=1 -D part=1 -o hardware/zat-transmitter/v2/case/Zat_Transmitter_V2_Case_Base.stl hardware/zat-shield-case/Zat_Shield_V2_Case.scad
openscad -D variant=1 -D part=2 -o hardware/zat-transmitter/v2/case/Zat_Transmitter_V2_Case_Lid.stl hardware/zat-shield-case/Zat_Shield_V2_Case.scad
```

The DevKit, LR22, cables, SMA bulkheads and antennas are not included in the STL. Their shapes are dimensional proxies in the editable source. The STLs are prototype enclosures; first-fit testing remains necessary for the exact boards, modules, USB leads, connector nuts, pigtail routing, and lid clearance.

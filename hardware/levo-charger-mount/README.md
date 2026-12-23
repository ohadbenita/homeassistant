# Benita wall mount for the 2020 Turbo Levo charger

![Mount with illustrative charger, leads and plugs](loaded.png)

The horizontal cradle supports the four feet and leaves the LED and both end connectors exposed. Each lower hanger carries a loose coil behind a raised rim. Slide the cable into the front slot and rest the plug's shoulder on the fork. Lift the plug and slide the lead forward to release it.

## Check the fit first

Print [fit-gauge.3mf](fit-gauge.3mf) and try the disconnected charger in the **184 × 84 mm** opening. The case should drop in freely. Check both leads in the **10 mm** notch. Each should slide through without squeezing, while its plug stays above the notch. The gauge tests the outline and slot width only.

The design targets the standard [2020 Turbo Levo 42 V, 4 A charger](https://www.specialized.com/lu/de/turbo-levo/p/170520). [Specialized](https://support.specialized.com/kb/en_us/content/ECV3-7838/Specialized-Charger-Rosenberger-Connector) gives approximate dimensions of 172 × 80 × 38 mm. The [Levo manual](https://www.emtbforums.com/Levo/2019%20Specialized%20Turbo%20Levo%20Manual.pdf) lists 179 × 80 × 37.2 mm for the SBC-C04. The render shows representative plugs. The CAD checks use a 30 mm diameter, 55 mm tall plug body and an 8 mm lead. Actual connector shape, printed fit and load capacity remain untested.

## Print on the Ender-3 V3 KE

Open each 3MF as a project in Creality Print. Confirm your material and printer settings and slice locally. The projects contain no print job or automatic pause.

| Part | Size in mm | PETG estimate | Time estimate |
| --- | --- | --- | --- |
| [Fit gauge](fit-gauge.3mf) | 190 × 121 × 3 | 9.5 g | 20 min |
| [One-piece mount](mount.3mf) | 194 × 176 × 116.2 | 442 g | 16 h 31 min |

Both projects were reopened and sliced in Creality Print 7.2.2 with the [Ender-3 V3 KE](https://www.creality.com/support/creality-ender-3-v3-ke) 0.4 mm nozzle profile. The back lies flat on the bed with the writing facing up. Use 0.2 mm layers, five walls, six top and bottom layers, 25% gyroid, a 5 mm outer brim and no supports.

**Optional two-tone lettering.** The raised script and stripes occupy the last six layers. For the colors shown, pause after Z = 115.0 mm and change to a contrasting PETG before layer 576 at Z = 115.2 mm. Check the preview if you change layer height. A single color also works.

## Install

![Empty cradle with screw holes, cable saddles and plug forks](mount.png)

1. Print the [A4 template](drill-template.svg) at 100% with scaling disabled. Verify the 100 mm line and compare the four marks with your print. Hole centers are 146 mm apart horizontally and 77 mm vertically.
2. Leave space above to lift the charger out, on both sides for straight cable exits and below for the hanging loops. Level the template and mark the wall.
3. Choose anchors and screws suited to your wall. The four through holes are 5 mm with 10 mm, 90° countersinks for approximately 4 mm flat-head screws. Mount the empty cradle, seating each head flush without crushing the plastic.
4. Check the support with a dummy load before using it. Set the disconnected charger feet down and keep the cable loops loose. Avoid pulling on the connectors.

This is a storage mount. For charging, follow the [charger instructions](https://www.manualslib.com/manual/2488834/Specialized-Sbc-C04.html?page=3) and use a stable, level, heat-resistant surface with the charger uncovered and well ventilated.

## Edit or reproduce

Use [mount.step](mount.step) for CAD edits. The [mount STL](mount.stl) and [gauge STL](fit-gauge.stl) are in millimeters. The lettering is drawn in [lettering.py](lettering.py) and needs no installed font.

Run in this directory with Python 3.11 in a virtual environment.

```sh
python -m pip install cadquery==2.8.0 shapely==2.2.0 trimesh==5.2.6 manifold3d==4.0.0 scipy networkx
python mount.py
python check_fit.py
```

The generator writes both STLs and the STEP file. The 3MF projects, template and renders are separate snapshots. Refresh these and recheck dimensions, screw access and layer heights if the geometry changes.

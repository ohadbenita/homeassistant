# Benita wall mount for the 2020 Turbo Levo charger

![Mount with illustrative charger, leads and plugs](loaded.png)

The horizontal cradle supports the four feet and leaves the LED and both end connectors exposed. Each lower hanger carries a loose coil behind a raised rim. Slide the cable into the front slot and rest the plug's shoulder on the fork. Lift the plug and slide the lead forward to release it.

## Check the fit first

Print [fit-gauge.3mf](fit-gauge.3mf) and try the disconnected charger in the **184 × 84 mm** opening. The case should drop in freely. Check both leads in the **10 mm** notch. Each should slide through without squeezing, while its plug stays above the notch. The gauge tests the outline and slot width only.

The design targets the standard [2020 Turbo Levo 42 V, 4 A charger](https://www.specialized.com/lu/de/turbo-levo/p/170520). [Specialized](https://support.specialized.com/kb/en_us/content/ECV3-7838/Specialized-Charger-Rosenberger-Connector) gives approximate dimensions of 172 × 80 × 38 mm. The [Levo manual](https://www.emtbforums.com/Levo/2019%20Specialized%20Turbo%20Levo%20Manual.pdf) lists 179 × 80 × 37.2 mm for the SBC-C04. The render shows representative plugs. The CAD checks use a 30 mm diameter, 55 mm tall plug body and an 8 mm lead. Actual connector shape, printed fit and load capacity remain untested.

## Print on the Ender-3 V3 KE

Open each 3MF as a project in Creality Print. Confirm your material and printer settings and slice locally. Both projects select the yellow CR-PETG profile saved as `Flow rate 0.9`. Its inherited flow ratio is 0.95. The projects contain no print job or automatic pause.

| Part | Size in mm | PETG estimate | Time estimate |
| --- | --- | --- | --- |
| [Fit gauge](fit-gauge.3mf) | 190 × 121 × 3 | 9.3 g | 39 min |
| [One-piece mount](mount.3mf) | 194 × 166 × 109.2 | 367 g | 13 h 57 min |

Both projects were reopened and sliced in Creality Print 7.2.2 with the [Ender-3 V3 KE](https://www.creality.com/support/creality-ender-3-v3-ke) 0.4 mm nozzle profile. The back lies flat on the bed with the writing facing up. Use 0.2 mm layers, five walls, six top and bottom layers, 25% gyroid and no supports. The mount uses a 5 mm outer brim.

**Gauge adhesion.** Open the gauge 3MF as a project on its own. The STL only contains the geometry. The gauge uses a 4 mm outer brim with a 0.05 mm gap on textured PEI. The first layer prints at 15 mm/s with 300 mm/s² acceleration. Maximum extrusion speeds on layers two and three are 25 and 35 mm/s. The gradual speed increase continues over eight layers. Check that Preview lists a brim (about 0.57 g) and a total of about 39 minutes. Peel the brim away from the outer edge and the cable notch before checking the fit.

**Optional two-tone lettering.** The raised script and stripes occupy the last six layers. For the colors shown, pause after Z = 108.0 mm and change to a contrasting PETG before layer 541 at Z = 108.2 mm. Check the preview if you change layer height. A single color also works.

## Weight and load comparison

The original [37e8aae design](https://github.com/ohadbenita/homeassistant/tree/37e8aae/hardware/levo-charger-mount) sliced at 442 g and 16 h 31 min. With the same print settings, this revision saves **75 g and 2 h 34 min**. It opens up the backplate, shelf and coil saddles, widens the support ribs from 12 to 15 mm and adds material around the screws. The plug forks sit 8 mm closer to the wall. The flat winding depth at each saddle crown is 41 mm, down from 45 mm. The charger seat, slot widths and drilling pattern are unchanged.

The optional [static comparison](check_load.py) applies 10 N downward across the whole mount, with 2 N per charger foot and 0.5 N each per coil and plug. It models a symmetric half with the rear face fixed within 6 mm of the screw centers. Both versions use the same assumed uniform solid material (elastic modulus 1,500 MPa, Poisson ratio 0.35). The raised lettering is excluded.

| Maximum mesh size | Design | Front foot motion | Plug motion | Peak von Mises stress |
| --- | --- | --- | --- | --- |
| 2.5 mm | Original | 0.0115 mm | 0.0832 mm | 0.269 MPa |
| 2.5 mm | Revised | 0.0067 mm | 0.0302 mm | 0.244 MPa |
| 2 mm | Original | 0.0121 mm | 0.0957 mm | 0.251 MPa |
| 2 mm | Revised | 0.0070 mm | 0.0322 mm | 0.197 MPa |

Both mesh sizes predict less flex under this load. The table shows one run. Meshing can vary slightly between runs, and local stress peaks vary with mesh size. The calculation omits print layers, infill, long-term creep, impact, cable pulls, self-weight and anchor behavior. It cannot establish a breaking load or certify equal printed strength.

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

To repeat the optional comparison, run the following from this directory in the Git checkout. Keep the earlier design in a temporary directory.

```sh
python -m pip install gmsh==5.0.0 scikit-fem==12.0.2 cvxopt==1.3.3
original=$(mktemp -d)
git show 37e8aae:hardware/levo-charger-mount/mount.py > "$original/mount.py"
cp lettering.py check_load.py "$original/"
for size in 2.5 2
do
    python "$original/check_load.py" --size "$size"
    python check_load.py --size "$size"
done
```

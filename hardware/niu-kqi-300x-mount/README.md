# Benita wall mount for the NIU KQi 300X charger

![CAD preview of the charger, coiled leads and parked plugs](loaded.png)

The charger drops in from above with its rubber strips down. Both short ends stay open for the leads. The two curved hangers take loose loops, and each has a front slot to hold the unplugged end. The charger and leads in the preview are illustrative.

## Check the fit first

The caliper photos show a case about **146.85 × 63.28 × 36 mm**. The tray has a **150 × 66 mm** clear footprint and an open top. That leaves about 1.6 mm at each end and 1.4 mm along each long edge when centered.

1. Print the [fit gauge](fit-gauge.3mf) or use the [gauge STL](fit-gauge.stl) at 100%. The estimate is 9 g of PETG and 21 minutes.
2. Set the unplugged charger in the frame. Its base should settle flat without force. Check both cable exits against the low stops in the [empty mount view](mount.png).
3. Point the two tabs away from you. Slide the mains cord into the left 10 mm slot and the scooter cord into the right 8 mm slot. Check that the jacket slides freely and each plug shoulder spans the opening. The gauge checks widths only. The full forks have a 15 mm thick seat and raised tips.
4. If a lead binds or the plug slips through, adjust the relevant slot in `PARKS` and regenerate the parts. Keep the main part at 100% scale so the screw holes stay true.

## Print the mount

[Creality Print project](mount.3mf) · [STL](mount.stl) · [Editable STEP solid](mount.step) · [A4 drill template](drill-template.pdf)

![Empty mount showing the countersinks, tray vents, cable saddles and raised Benita script](mount.png)

The one-piece print measures **160 mm wide × 167 mm high × 97.2 mm deep** on the wall. Print with the backplate on the bed, lettering up. Both 3MF files are unsliced projects for the Ender-3 V3 KE with a 0.4 mm nozzle. Creality Print estimated 313 g of PETG and 11 h 58 min for the mount.

- Use 0.20 mm layers including the first layer, 5 walls, 6 top and bottom layers, 25% gyroid infill and a 5 mm outer brim. Both projects sliced with supports off.
- The raised script and lightning flashes occupy the last 1.2 mm. The projects use one color. For the two-tone finish shown, change filament **after Z = 96.0 mm**, before layer 481 at Z = 96.2 mm with these settings. Preview the six accent layers before printing.

## Install and use

1. Print the template at actual size on A4. Verify the 100 mm bar and compare the four centers with the print. Leave clearance above the tray for loading, at both ends for cable bends and below for the loops.
2. Level the top pair and mark all four centers. Spacing is **120 mm horizontally × 75 mm vertically**. The holes are 5 mm through with 10 mm, 90° countersinks. Use compatible flat-head screws and anchors suited to your wall. Seat the heads flush before placing the charger.
3. With the charger unplugged, lower it onto the tray. Check that it rests on the case feet, with no pressure on either cable exit. Drape the loose loops behind the raised rims. Slide each cord in from the front and lower the plug onto the fork. Lift the plug to release it.

The digital checks cover geometry. Physical fit, printed strength and thermal performance have not been tested. Use the loops for storage and follow the charger instructions for charging.

## Rebuild or customize

Run in this directory with Python 3.11 in a virtual environment.

```sh
python -m pip install cadquery==2.8.0 shapely==2.2.0 trimesh==5.2.6 manifold3d==4.0.0 networkx
python mount.py
python check_fit.py
```

[The model](mount.py) builds the STLs and STEP file. [The lettering](lettering.py) uses curves, so it needs no installed font. [The fit checks](check_fit.py) test the supplied dimensions independently with solid intersections, including the charger insertion path, cable exits, plug seats, cord entry and screw access. Update the checks and re-slice the STLs after geometry changes. The projects, illustrations and template are separate exports.

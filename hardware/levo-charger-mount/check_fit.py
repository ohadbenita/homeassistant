"""Check the delivered meshes against nominal geometry, in millimetres."""

from pathlib import Path

import numpy as np
import trimesh as tr

HERE = Path(__file__).parent


def box(center, size):
    return tr.creation.box(size).apply_translation(center)


def cylinder(center, radius, height, axis=2):
    part = tr.creation.cylinder(radius, height, sections=64)
    part.apply_transform(tr.geometry.align_vectors([0, 0, 1], np.eye(3)[axis]))
    return part.apply_translation(center)


def check_mesh(name):
    mesh = tr.load_mesh(HERE / name)
    assert mesh.is_volume and mesh.body_count == 1 and mesh.area_faces.min() > 0
    assert (mesh.extents <= [210, 210, 240]).all()  # allow 5 mm brim on KE
    assert mesh.bounds[0, 2] == 0
    return mesh


def check_mount():
    mount = check_mesh("mount.stl")

    def check(label, probe, contact=False):
        overlap = tr.boolean.intersection([mount, probe], engine="manifold").volume
        assert np.isfinite(overlap) and (overlap > 0.0001) == contact, (label, overlap)

    # Test positive material intersections as well as clearances.
    check("backplate", box([0, 19, 3], [5, 5, 4]), contact=True)
    check("charger insertion", box([0, 51.5, 50], [179, 100, 80]))
    for sign in (-1, 1):
        for x in (78, 81):
            for z in (19, 81):
                check("foot clearance", cylinder([sign * x, 1.2, z], 5, 2.4, 1))
                check("foot support", cylinder([sign * x, -0.3, z], 5, 0.5, 1), contact=True)
        check("cable exit", box([112 * sign, 20, 50], [52, 25, 28]))
        for y in (23, -54):
            check("screw", cylinder([73 * sign, y, 2], 2.1, 20))
            start = 8 if y > 0 else 6
            check("driver", cylinder([73 * sign, y, start + 62], 7.5, 124))
            check("screw seat", cylinder([73 * sign, y, 1], 6, 1), contact=True)
        x = 51 * sign
        check("lead insertion", box([x, -96, 101], [8, 42, 40]))
        check("plug", cylinder([x, -57, 81], 15, 55, 1))
        check("coil", box([x, -87, 27], [10, 9, 40]))


if __name__ == "__main__":
    check_mesh("fit-gauge.stl")
    check_mount()
    print("Both meshes and nominal clearances passed.")

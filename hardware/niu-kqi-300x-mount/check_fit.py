"""Check exported meshes with independent probes, in millimetres."""

from pathlib import Path

import numpy as np
import trimesh as tr


def load(name):
    part = tr.load_mesh(Path(__file__).with_name(name))
    assert part.is_volume and part.body_count == 1 and part.area_faces.min() > 0
    assert part.bounds[0, 2] == 0
    assert (part.extents <= [210, 210, 240]).all()
    return part


def box(center, dims):
    return tr.creation.box(dims).apply_translation(center)


def check(part, label, probe, contact=False):
    overlap = tr.boolean.intersection([part, probe], engine="manifold").volume
    assert np.isfinite(overlap) and overlap >= -1e-6
    assert (overlap > 0.0001) == contact, (label, overlap)


def test_mount():
    mount = load("mount.stl")
    gauge = load("fit-gauge.stl")
    np.testing.assert_allclose(mount.extents, [160, 167, 97.2], atol=0.01)
    check(gauge, "body", box([0, 0, 1], [146.85, 63.28, 5]))
    # Sweep the body through the open top. Test either end with the same
    # oversized connector envelope and the same uninterrupted insertion path.
    check(mount, "drop-in", box([0, 50.05, 39], [146.85, 100, 63.28]))
    for sign, diameter in [(-1, 8), (1, 6)]:
        check(mount, "floor", box([sign * 60, -0.5, 39], [10, 1, 45]), True)
        check(mount, "stop", box([sign * 77, 5, 18], [2, 2, 2]), True)
        check(mount, "connector", box([sign * 88, 50, 39], [32, 88, 24]))
        for y in [23, -52]:
            x = sign * 60
            for label, radius, z, h in [("shank", 2.15, 3, 12), ("driver", 8, 63, 114)]:
                check(mount, label, tr.creation.cylinder(radius, h).apply_translation([x, y, z]))
            check(mount, "seat", box([x + 4, y, 1], [1, 1, 1]), True)
        x = sign * 42
        check(gauge, "test slot", box([x, 60, 1], [diameter, 30, 5]))
        check(mount, "cord entry", box([x, -93, 90], [diameter, 40, 30]))
        check(mount, "plug shoulder", box([x, -54, 78], [28, 55, 18]))
        check(mount, "fork support", box([x, -83, 78], [16, 1, 6]), True)
        check(mount, "coil", box([x, -83, 24], [8, 11, 34]))
    print("Mount and gauge mesh, insertion, lead and fastener checks passed.")


if __name__ == "__main__":
    test_mount()

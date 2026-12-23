"""NIU KQi 300X. Millimetres. X right, Y up, Z away from wall (print height)."""

from pathlib import Path

import cadquery as cq
import trimesh

from lettering import lettering

HERE = Path(__file__).parent
LENGTH, WIDTH = 150, 66  # clear drop-in bay for 146.85 x 63.28
BACK = 6
FACE = BACK + WIDTH + 24
PARKS = [(-42, 10), (42, 8)]  # x, open throat width
HOLES = [(x, y) for x in (-60, 60) for y in (-52, 23)]


def block(x, y, z, dx, dy, dz):
    return cq.Workplane().box(dx, dy, dz, centered=False).translate((x, y, z))


def profile(x, span, yz):
    return cq.Workplane("YZ", origin=(x, 0, 0)).polyline(yz).close().extrude(span)


def backplate():
    plate = block(-80, -132, 0, 160, 167, BACK).edges("|Z").fillet(15)
    for y, h, w in [(-69, 48, 78), (10, 16, 79)]:
        hole = block(-w / 2, y, -1, w, h, BACK + 2).edges("|Z").fillet(min(13, h / 2 - 0.1))
        plate = plate.cut(hole)
    return (
        plate.faces(">Z")
        .edges()
        .fillet(1.3)
        .faces(">Z")
        .workplane()
        .pushPoints(HOLES)
        .cskHole(5, 10, 90)
    )


def tray():
    # Floor and sloping fascia. Diamond vents close gradually in print orientation.
    end, front = LENGTH / 2, BACK + WIDTH
    part = (
        profile(
            -end - 5,
            LENGTH + 10,
            [
                (0, 3),
                (0, front),
                (13, front + 13),
                (13, FACE),
                (-15, FACE),
                (-15, front + 8),
                (-7, front),
                (-7, 3),
            ],
        )
        .edges(">Z and |Y")
        .fillet(7)
    )
    for x in [-32, 0, 32]:
        vent = (
            cq.Workplane("XZ", origin=(x, 1, front - WIDTH / 2))
            .polyline([(-12, -12), (0, -25), (12, -12), (12, 12), (0, 25), (-12, 12)])
            .close()
            .extrude(10)
            .edges("|Y")
            .fillet(4)
        )
        part = part.cut(vent)
    # Low stops on the corners leave a clear channel for both leads.
    rear = profile(end, 5, [(-1, 3), (10, 3), (10, 20), (0, 26), (-1, 26)])
    toe = profile(
        end,
        5,
        [(-1, front - 20), (0, front - 20), (10, front - 10), (10, front + 15), (-1, front + 15)],
    )
    brace = profile(end - 26, 10, [(-6, 3), (-30, 3), (-12, front - 14), (-6, front - 8)])
    for detail in [rear, toe, brace]:
        part = part.union(detail).union(detail.mirror("YZ"))
    return part.edges().fillet(1.25)


def saddle(slot):
    # A 30 mm radius arch supports a loose coil behind the raised front rim.
    axis = (0, -119, 3)
    crown = cq.Workplane("XY", origin=axis).circle(30).extrude(39)
    crown = crown.union(cq.Solid.makeCone(30, 42, 12, (0, -119, 42)))
    crown = crown.union(cq.Workplane("XY", origin=(0, -119, 54)).circle(42).extrude(6))
    crop = block(-29, -119, 0, 58, 48, 64).edges("|Z and <Y").fillet(6)
    tunnel = block(-17, -112, 0, 34, 11, 64).edges("|Z").fillet(5)
    crown = crown.intersect(crop).cut(tunnel).edges().fillet(1.5)
    # Push the cord in sideways under the plug. Tips keep its shoulder parked.
    fork = profile(-17, 34, [(-97, 57), (-97, 96), (-78, 96), (-78, 92), (-82, 88), (-82, 57)])
    cut = cq.Workplane("XZ", origin=(0, -70, 74)).circle(slot / 2).extrude(35)
    cut = cut.union(block(-slot / 2, -105, 74, slot, 35, 26))
    fork = fork.cut(cut).edges("|Y and >Z").fillet(2.8).edges().fillet(1.2)
    return crown.union(fork)


def mount():
    model = backplate().union(tray())
    for x, slot in PARKS:
        model = model.union(saddle(slot).translate((x, 0, 0)))
    for shape in lettering().geoms:
        mark = cq.Workplane("XY", origin=(0, 0, FACE - 0.4))
        for ring in [shape.exterior, *shape.interiors]:
            mark = mark.polyline(list(ring.coords)[:-1]).close()
        model = model.union(mark.extrude(1.6))
    return model


def gauge():
    # Test the footprint and both lead diameters on a thin, flat frame.
    frame = (
        block(-LENGTH / 2 - 3, -WIDTH / 2 - 3, 0, LENGTH + 6, WIDTH + 6, 2.4).edges("|Z").fillet(3)
    )
    frame = frame.cut(block(-LENGTH / 2, -WIDTH / 2, -1, LENGTH, WIDTH, 5))
    for x, slot in PARKS:
        tab = block(x - 17, WIDTH / 2 + 1, 0, 34, 32, 2.4).edges("|Z").fillet(3)
        gap = (
            block(x - slot / 2, WIDTH / 2 + 7, -1, slot, 30, 5)
            .edges("|Z and <Y")
            .fillet(slot / 2 - 0.01)
        )
        frame = frame.union(tab.cut(gap))
    return frame


def export(name, part):
    assert part.solids().size() == 1 and part.val().isValid()
    path = HERE / (name + ".stl")
    part.val().exportStl(str(path), 0.04, 0.14, relative=False)
    mesh = trimesh.load_mesh(path)
    mesh.update_faces(mesh.nondegenerate_faces(height=1e-6))
    assert mesh.body_count == 1 and mesh.is_volume
    mesh.export(path)
    print(name, mesh.extents, mesh.volume / 1000, "cm³")
    if name == "mount":
        cq.exporters.export(part, str(HERE / "mount.step"))


if __name__ == "__main__":
    export("fit-gauge", gauge())
    export("mount", mount())

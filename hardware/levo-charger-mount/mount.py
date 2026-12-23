"""2020 Turbo Levo charger cradle, in mm. X right, Y up, Z out of the wall."""

from pathlib import Path

import cadquery as cq
import trimesh

from lettering import lettering

OUT = Path(__file__).parent
LENGTH, WIDTH = 184, 84  # clear space between stops
SLOT = 10  # cable diameter clearance, smaller than the plug shoulder
BACK = 6
SEAT = 8  # front of the reinforced upper screw pads
FACE = SEAT + WIDTH + 16
SCREW_X = 73
TOP, BOTTOM = 23, -54
HOOKS = (-51, 51)


def block(x, y, z, dx, dy, dz):
    return cq.Workplane().box(dx, dy, dz, centered=False).translate((x, y, z))


def side(x, width, profile):
    """Extrude a (depth, height) outline laterally."""
    return (
        cq.Workplane("YZ", origin=(x, 0, 0))
        .polyline([(h, d) for d, h in profile])
        .close()
        .extrude(width)
    )


def plate():
    w = LENGTH + 10
    p = block(-w / 2, -131, 0, w, 166, BACK).edges("|Z").fillet(15)
    # Leave a full-depth frame around the attachment points.
    window = block(-58, -78, -1, 116, 95, BACK + 2).edges("|Z").fillet(17)
    notch = block(-14, -145, -1, 28, 52, BACK + 2).edges("|Z").fillet(13)
    p = p.cut(window).cut(notch).faces(">Z").edges().fillet(1.2)
    p = (
        p.faces(">Z")
        .workplane()
        .pushPoints([(-SCREW_X, BOTTOM), (SCREW_X, BOTTOM)])
        .cskHole(5, 10, 90)
    )
    # Pads behind the shelf spread the load around the upper screw holes.
    pad = block(61, -5, 4, 29, 38, SEAT - 4).edges("|Z").fillet(9)
    pad = pad.faces(">Z").edges().fillet(1.2)
    p = p.union(pad).union(pad.mirror("YZ"))
    p = p.faces(">Z").workplane().pushPoints([(-SCREW_X, TOP), (SCREW_X, TOP)]).cskHole(5, 10, 90)
    # Tie each hanger to the lower screw while keeping the driver path clear.
    brace = block(59, -108, 4, 29, 72, 8).edges("|Z").fillet(10)
    brace = brace.cut(cq.Workplane("XY").center(SCREW_X, BOTTOM).circle(9).extrude(15))
    brace = brace.faces(">Z").edges().fillet(1.2)
    return p.union(brace).union(brace.mirror("YZ"))


def shelf():
    # A V-shaped cutout joins the two rails gradually when printed back down.
    end, front = LENGTH / 2, SEAT + WIDTH
    rail = side(
        -end - 5,
        LENGTH + 10,
        [
            (3, -8),
            (front, -8),
            (front + 7, -15),
            (FACE, -15),
            (FACE, 12),
            (front + 12, 12),
            (front, 0),
            (3, 0),
        ],
    )
    rail = rail.edges(">Z and |Y").fillet(3)
    window = (
        cq.Workplane("XZ", origin=(0, 15, 0))
        .polyline([(-61, 0), (-61, front - 73), (0, front - 8), (61, front - 73), (61, 0)])
        .close()
        .extrude(36)
    )
    rail = rail.cut(window)
    rear = side(end, 5, [(3, -1), (29, -1), (24, 10), (3, 10)])
    nose = side(
        end, 5, [(front - 25, -1), (front - 14, 10), (front + 11.5, 10), (front + 11.5, -1)]
    )
    rib = side(end - 25, 15, [(3, -7), (front - 3, -7), (front - 10, -14), (3, -44)])
    stops = rear.union(nose).union(rib)
    return rail.union(stops).union(stops.mirror("YZ")).edges().fillet(1.4)


def hanger():
    # The curved crown carries the coil. A 45 degree flare retains it.
    base = cq.Workplane("XY", origin=(0, -129, 3)).circle(36).extrude(44)
    flare = cq.Solid.makeCone(36, 48, 12, (0, -129, 47))
    rim = cq.Workplane("XY", origin=(0, -129, 59)).circle(48).extrude(4)
    clip = block(-30, -130, 0, 60, 60, 85).edges("|Z and <Y").fillet(7)
    body = base.union(flare).union(rim).intersect(clip)
    body = body.edges().fillet(1.6)
    # Slide the insulated cable in from the front. The shoulder rests on both prongs.
    fork = side(-19, 38, [(60, -101), (107, -101), (107, -81), (103, -81), (99, -85), (60, -85)])
    slot = (
        cq.Workplane("XZ", origin=(0, -72, 78))
        .circle(SLOT / 2)
        .extrude(36)
        .union(block(-SLOT / 2, -108, 78, SLOT, 36, 30))
    )
    fork = fork.cut(slot).edges("|Y and >Z").fillet(3).edges().fillet(1.3)
    return body.union(fork)


def structure():
    rail, hook = shelf(), hanger()
    part = plate().union(rail)
    for x in HOOKS:
        part = part.union(hook.translate((x, 0, 0)))
    # Carry the opening through the plate, with a concentric arch under each coil.
    for x in HOOKS:
        arch = cq.Workplane("XY", origin=(x, -129, -1)).circle(28).extrude(66)
        flat = block(x - 30, -124, -1, 60, 27, 66)
        opening = arch.intersect(flat).edges("|Z").fillet(5)
        part = part.cut(opening)
    return part


def mount():
    part = structure()
    # Put the entire relief above the tops of both forks for a single color change.
    for shape in lettering().geoms:
        logo = cq.Workplane("XY", origin=(0, 0, FACE - 0.3))
        for ring in [shape.exterior, *shape.interiors]:
            logo = logo.polyline(list(ring.coords)[:-1]).close()
        part = part.union(logo.extrude(1.5))
    return part


def gauge():
    # Flat frame with an open-ended sample of the fork slot outside one long edge.
    l, w = LENGTH / 2, WIDTH / 2
    frame = block(-l - 3, -w - 3, 0, LENGTH + 6, WIDTH + 6, 3).edges("|Z").fillet(3)
    tab = block(-19, w + 1, 0, 38, 33, 3).edges("|Z").fillet(3)
    cut = block(-SLOT / 2, w + 8, -1, SLOT, 30, 5).edges("|Z and <Y").fillet(SLOT / 2 - 0.01)
    return frame.cut(block(-l, -w, -1, LENGTH, WIDTH, 5)).union(tab).cut(cut)


if __name__ == "__main__":
    for name, model in [("mount", mount()), ("fit-gauge", gauge())]:
        assert model.val().isValid() and model.solids().size() == 1
        model.val().exportStl(str(OUT / f"{name}.stl"), 0.05, 0.12, relative=False)
        # OCC can emit zero-area facets at the poles of rounded corners.
        path = OUT / f"{name}.stl"
        mesh = trimesh.load_mesh(path)
        mesh.update_faces(mesh.nondegenerate_faces(height=1e-6))
        assert mesh.is_volume and mesh.body_count == 1
        mesh.export(path)
        if name == "mount":
            cq.exporters.export(model, str(OUT / "mount.step"))

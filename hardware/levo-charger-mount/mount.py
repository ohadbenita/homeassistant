"""2020 Turbo Levo charger cradle, in mm. X right, Y up, Z out of the wall."""

from pathlib import Path

import cadquery as cq
import trimesh

from lettering import lettering

OUT = Path(__file__).parent
LENGTH, WIDTH = 184, 84  # clear space between stops
SLOT = 10  # cable diameter clearance, smaller than the plug shoulder
BACK = 6
SCREWS = [(x, y) for x in (-73, 73) for y in (-54, 23)]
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
    p = block(-w / 2, -141, 0, w, 176, BACK).edges("|Z").fillet(15)
    window = block(-46, -75, -1, 92, 55, BACK + 2).edges("|Z").fillet(15)
    p = p.cut(window).faces(">Z").edges().fillet(1.2)
    return p.faces(">Z").workplane().pushPoints(SCREWS).cskHole(5, 10, 90)


def shelf():
    # A V-shaped cutout joins the two rails gradually when printed back down.
    end, front = LENGTH / 2, BACK + WIDTH
    tip = front + 25
    rail = side(
        -end - 5,
        LENGTH + 10,
        [
            (3, -8),
            (front, -8),
            (front + 7, -15),
            (tip, -15),
            (tip, 12),
            (front + 12, 12),
            (front, 0),
            (3, 0),
        ],
    )
    rail = rail.edges(">Z and |Y").fillet(7)
    window = (
        cq.Workplane("XZ", origin=(0, 15, 0))
        .polyline([(-37, 0), (-37, front - 47), (0, front - 8), (37, front - 47), (37, 0)])
        .close()
        .extrude(36)
    )
    rail = rail.cut(window)
    rear = side(end, 5, [(3, -1), (29, -1), (24, 10), (3, 10)])
    nose = side(end, 5, [(front - 25, -1), (front - 14, 10), (front + 16, 10), (front + 16, -1)])
    rib = side(end - 24, 12, [(3, -7), (front - 5, -7), (front - 13, -12), (3, -37)])
    stops = rear.union(nose).union(rib)
    return rail.union(stops).union(stops.mirror("YZ")).edges().fillet(1.4)


def hanger():
    # The curved crown carries the coil. A 45 degree flare retains it.
    base = cq.Workplane("XY", origin=(0, -129, 3)).circle(36).extrude(48)
    flare = cq.Solid.makeCone(36, 51, 15, (0, -129, 51))
    rim = cq.Workplane("XY", origin=(0, -129, 66)).circle(51).extrude(5)
    clip = block(-34, -128, 0, 68, 60, 85).edges("|Z and <Y").fillet(7)
    body = base.union(flare).union(rim).intersect(clip)
    opening = block(-19, -120, 0, 38, 12, 82).edges("|Z").fillet(5.9)
    body = body.cut(opening).edges().fillet(1.6)
    # Drop the bare lead in from the front. The shoulder rests on both prongs.
    fork = side(-19, 38, [(68, -101), (115, -101), (115, -81), (111, -81), (107, -85), (68, -85)])
    slot = (
        cq.Workplane("XZ", origin=(0, -72, 86))
        .circle(SLOT / 2)
        .extrude(36)
        .union(block(-SLOT / 2, -108, 86, SLOT, 36, 30))
    )
    fork = fork.cut(slot).edges("|Y and >Z").fillet(3).edges().fillet(1.3)
    return body.union(fork)


def mount():
    rail, hook = shelf(), hanger()
    part = plate().union(rail)
    for x in HOOKS:
        part = part.union(hook.translate((x, 0, 0)))
    # Put the entire relief above the tops of both forks for a single color change.
    face = BACK + WIDTH + 25
    for shape in lettering().geoms:
        logo = cq.Workplane("XY", origin=(0, 0, face - 0.3))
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

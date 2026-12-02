#!/usr/bin/env python3
"""Export/import FreeRouting DSN/SES files for the USB-C Power Hub V2 board."""

import sys
from pathlib import Path

import pcbnew


ROOT = Path(__file__).resolve().parent
BOARD_PATH = ROOT / "USB_C_Power_Hub_V2.kicad_pcb"
DSN_PATH = ROOT / "USB_C_Power_Hub_V2.dsn"
SES_PATH = ROOT / "USB_C_Power_Hub_V2.ses"


def mm(value):
    return pcbnew.FromMM(value)


def point(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def add_track(board, net, start, end, width, layer):
    track = pcbnew.PCB_TRACK(board)
    track.SetStart(point(*start))
    track.SetEnd(point(*end))
    track.SetWidth(mm(width))
    track.SetLayer(layer)
    track.SetNet(net)
    board.Add(track)


def add_via(board, net, position, diameter=0.6, drill=0.3):
    via = pcbnew.PCB_VIA(board)
    via.SetViaType(pcbnew.VIATYPE_THROUGH)
    via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    via.SetPosition(point(*position))
    via.SetWidth(mm(diameter))
    via.SetDrill(mm(drill))
    via.SetNet(net)
    board.Add(via)


def apply_manual_routes(board):
    nets = board.GetNetInfo().NetsByName()

    # The autorouter leaves this 3V3 trunk directly under the CC2 escape via.
    trunk = []
    for item in board.GetTracks():
        if isinstance(item, pcbnew.PCB_VIA) or item.GetNetname() != "3V3" or item.GetLayer() != pcbnew.In2_Cu:
            continue
        endpoints = {
            (round(pcbnew.ToMM(pos.x), 3), round(pcbnew.ToMM(pos.y), 3))
            for pos in (item.GetStart(), item.GetEnd())
        }
        if endpoints == {(83.324, 169.6), (106.324, 169.6)}:
            trunk.append(item)
    if len(trunk) != 1:
        raise RuntimeError(f"Expected one 3V3 inner-layer trunk, found {len(trunk)}")
    board.Remove(trunk[0])
    points = [
        (83.3243, 169.6004), (86.8, 169.6004), (87.1, 169.3),
        (88.2, 169.3), (88.5, 169.6004), (106.3243, 169.6004),
    ]
    for start, end in zip(points, points[1:]):
        add_track(board, nets["3V3"], start, end, 0.2, pcbnew.In2_Cu)

    cc2 = [(86.9, 169.25), (87.5, 169.25), (87.5, 170.0), (87.65, 170.0)]
    for start, end in zip(cc2, cc2[1:]):
        add_track(board, nets["PORT_4_CC2_SOURCE"], start, end, 0.2, pcbnew.F_Cu)
    add_via(board, nets["PORT_4_CC2_SOURCE"], (87.65, 170.0))
    add_track(
        board, nets["PORT_4_CC2_SOURCE"], (87.65, 170.0), (92.1587, 155.3109),
        0.2, pcbnew.B_Cu,
    )

    add_track(board, nets["GND"], (202.46, 45.4), (203.0, 45.4), 0.3, pcbnew.F_Cu)
    add_track(board, nets["GND"], (203.0, 45.4), (203.0, 108.0), 0.3, pcbnew.B_Cu)
    add_via(board, nets["GND"], (137.62, 108.7704))

    # These FreeRouting vias only touch F.Cu and add no layer transition.
    dangling_vias = {
        "PD_GATE": (87.3020, 28.2895),
        "BANK_A_DVDT": (58.3471, 121.0703),
        "PD_ISET": (65.8757, 29.2993),
        "COIL_PORT_6": (112.2700, 126.8339),
    }
    removed = set()
    for item in list(board.GetTracks()):
        if not isinstance(item, pcbnew.PCB_VIA):
            continue
        expected = dangling_vias.get(item.GetNetname())
        if expected is None:
            continue
        pos = item.GetPosition()
        actual = (pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y))
        if abs(actual[0] - expected[0]) < 0.002 and abs(actual[1] - expected[1]) < 0.002:
            removed.add(item.GetNetname())
            board.Remove(item)
    if removed != set(dangling_vias):
        raise RuntimeError(f"Expected to remove four unused vias, removed {sorted(removed)}")


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in {"export", "import"}:
        raise SystemExit("usage: route_board.py export|import")
    board = pcbnew.LoadBoard(str(BOARD_PATH))
    if len(list(board.GetFootprints())) != 124:
        raise RuntimeError("PCB footprint count does not match the 124-part netlist")
    if sys.argv[1] == "export":
        if not pcbnew.ExportSpecctraDSN(board, str(DSN_PATH)):
            raise RuntimeError("KiCad could not export the Specctra design")
        print(f"Exported {DSN_PATH.name}")
        return
    if not SES_PATH.is_file() or not pcbnew.ImportSpecctraSES(board, str(SES_PATH)):
        raise RuntimeError("KiCad could not import the FreeRouting session")
    apply_manual_routes(board)
    for zone in board.Zones():
        zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(BOARD_PATH), board)
    print(f"Imported {SES_PATH.name} and refilled copper zones")


if __name__ == "__main__":
    main()

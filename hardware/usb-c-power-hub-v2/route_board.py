#!/usr/bin/env python3
"""Export/import FreeRouting DSN/SES files for the USB-C Power Hub V2 board."""

import sys
from pathlib import Path

import pcbnew


ROOT = Path(__file__).resolve().parent
BOARD_PATH = ROOT / "USB_C_Power_Hub_V2.kicad_pcb"
DSN_PATH = ROOT / "USB_C_Power_Hub_V2.dsn"
SES_PATH = ROOT / "USB_C_Power_Hub_V2.ses"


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
    for zone in board.Zones():
        zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(BOARD_PATH), board)
    print(f"Imported {SES_PATH.name} and refilled copper zones")


if __name__ == "__main__":
    main()

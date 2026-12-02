#!/usr/bin/env python3
"""Build the JLCPCB placement file from KiCad positions and the assembly BOM."""

import csv
import sys
from pathlib import Path


def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: generate_cpl.py BOM_JLCPCB.csv positions.csv CPL_JLCPCB.csv")
    bom_path, positions_path, output_path = map(Path, sys.argv[1:])

    expected = set()
    with bom_path.open(newline="") as source:
        for row in csv.DictReader(source):
            expected.update(ref.strip() for ref in row["Designator"].split(","))

    placements = {}
    with positions_path.open(newline="") as source:
        for row in csv.DictReader(source):
            ref = row["Ref"].strip()
            if ref not in expected:
                continue
            if ref in placements:
                raise ValueError(f"Duplicate position for {ref}")
            if row["Side"].strip().lower() != "top":
                raise ValueError(f"JLCPCB assembly part {ref} is not on the top side")
            placements[ref] = row

    missing = expected - placements.keys()
    if missing:
        raise ValueError(f"Missing KiCad positions for BOM parts: {', '.join(sorted(missing))}")

    def sort_ref(ref):
        prefix = ref.rstrip("0123456789")
        suffix = ref[len(prefix):]
        return prefix, int(suffix or 0)

    with output_path.open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for ref in sorted(expected, key=sort_ref):
            position = placements[ref]
            x = float(position["PosX"])
            # KiCad exports negative Y; the Zat V2 JLCPCB CPL convention uses positive Y.
            y = -float(position["PosY"])
            rotation = float(position["Rot"])
            writer.writerow([ref, f"{x:.3f}mm", f"{y:.3f}mm", "Top", f"{rotation:.3f}"])

    print(f"Wrote {len(expected)} JLCPCB placements to {output_path}")


if __name__ == "__main__":
    main()

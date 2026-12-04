#!/usr/bin/env python3
"""Generate grouped inventory and JLCPCB assembly BOMs from the SKiDL netlist."""

import csv
import json
import re
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FABRICATION = ROOT / "fabrication"
NETLIST = ROOT / "netlist.json"


def sort_ref(ref):
    match = re.fullmatch(r"([A-Z]+)(\d+)", ref)
    return (match.group(1), int(match.group(2))) if match else (ref, 0)


def part_number(value):
    if value.startswith("USB-C"):
        return "C3025063"
    if value.startswith("TPS25810"):
        return "C473913"
    if value.startswith("TPS259470"):
        return "C3662799"
    if value.startswith("INA219"):
        return "C87469"
    if value.startswith("G6K-2F-Y"):
        return "C326376"
    if value.startswith("ULN2803A"):
        return "C73936"
    if value == "HUSB238 (20V / 3A strap)":
        return "C7471904"
    if value == "AO3401A":
        return "C15127"
    if value == "10V VGS clamp":
        return "C21564"
    if value == "10R":
        return "C510088"
    if value in {"10k", "10k 1%"}:
        return "C873663"
    if value == "100k 1%":
        return "C14675"
    if value == "100nF":
        return "C14663"
    if value == "1uF 25V":
        return "C52923"
    if value == "2.2nF":
        return "C1604"
    if value == "4.7nF":
        return "C106218"
    if value == "4.7k 1%":
        return "C99782"
    if value == "22.6k 1%":
        return "C5575672"
    if value == "49.9k 1%":
        return "C114624"
    if value == "374k 1%":
        return "C273774"
    if value == "825R 1%":
        return "C273766"
    if value == "5mR 2W 1%":
        return "C500617"
    if value == "10mR 1W 1%":
        return "C1518135"
    if value == "10uF 10V":
        return "C92765"
    if value == "10uF 35V":
        return "C3833584"
    if value == "47uF 10V":
        return "C5348867"
    if value == "150uF 6.3V low ESR":
        return "C486999"
    if value == "ESP32 DevKit row A" or value == "ESP32 DevKit row B":
        return "C41417327"
    return ""


def main():
    data = json.loads(NETLIST.read_text())
    parts = data["parts"]
    assert sum(p["value"].startswith("USB-C OUT") for p in parts) == 10
    assert len(parts) == 124

    grouped = defaultdict(list)
    for part in parts:
        code = part_number(part["value"])
        manual = part["ref"] in {"J2", "J3", "JP1", "PS1"}
        if not manual and not code:
            raise ValueError(f"No LCSC mapping for {part['ref']}: {part['value']}")
        grouped[(part["value"], part["footprint"], code, not manual)].append(part["ref"])

    rows = []
    jlc_rows = []
    for (value, footprint, code, assembly), refs in sorted(grouped.items(), key=lambda row: sort_ref(row[1][0])):
        refs = sorted(refs, key=sort_ref)
        designators = ",".join(refs)
        rows.append([designators, value, footprint, code, len(refs), "JLCPCB SMT" if assembly else "Manual / external"])
        if assembly:
            jlc_rows.append([designators, value, footprint, code, len(refs)])

    FABRICATION.mkdir(parents=True, exist_ok=True)
    with (ROOT / "BOM.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["Designator", "Comment", "Footprint", "LCSC Part #", "Quantity", "Assembly"])
        writer.writerows(rows)
    with (FABRICATION / "BOM_JLCPCB.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["Designator", "Comment", "Footprint", "LCSC Part #", "Quantity"])
        writer.writerows(jlc_rows)
    with (ROOT / "ACCESSORIES.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["Item", "Quantity", "Assembly note"])
        writer.writerows([
            ["J2/J3 female 1x15 2.54 mm socket headers", 2, "Through-hole; hand-solder to match the Zat V2 ESP32 shield fit"],
            ["VQE50W-Q24-S5 isolated 5 V converter", 1, "Through-hole module PS1; hand-solder"],
            ["Solder jumper", 1, "JP1 ships open; bridge only when the shield should power DevKit VIN"],
            ["ESP32 DevKit WROOM-32U", 1, "External module; attach a suitable U.FL antenna"],
            ["USB-C PD charger", 1, "External input; must offer a 20 V / 3 A profile"],
        ])

    print(f"Wrote BOMs for {len(parts)} parts; JLCPCB will place {len(jlc_rows)} grouped line items.")


if __name__ == "__main__":
    main()

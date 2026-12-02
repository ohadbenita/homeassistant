#!/usr/bin/env python3
"""Build the USB-C Power Hub V2 PCB from the SKiDL connectivity manifest."""

import json
from pathlib import Path

import pcbnew


ROOT = Path(__file__).resolve().parent
BOARD_PATH = ROOT / "USB_C_Power_Hub_V2.kicad_pcb"
WIDTH = 240.0
HEIGHT = 190.0
PORT_START = 16.5
PORT_PITCH = 23.0


def v(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


def footprint_file(library, name):
    custom = ROOT / "lib" / f"{library}.pretty"
    directory = custom if custom.exists() else Path("/usr/share/kicad/footprints") / f"{library}.pretty"
    path = directory / f"{name}.kicad_mod"
    if not path.is_file():
        raise FileNotFoundError(path)
    return directory, name


def position_for(part, port_groups):
    ref, value = part["ref"], part["value"]
    if ref == "J1":
        return 55, 3.1, 180
    if ref == "PS1":
        return 130, 79, 270
    if ref == "J2":
        return 205, 20, 0
    if ref == "J3":
        return 205, 45.4, 0
    if ref == "JP1":
        return 204, 56, 0
    if ref == "U1":
        return 70, 23, 0
    if ref in {"Q1", "D1", "R1", "R2", "R3", "C1"}:
        return {
            "Q1": (89, 30, 0), "D1": (96, 25, 0), "R1": (66, 30, 0),
            "R2": (86, 24, 0), "R3": (91, 24, 0), "C1": (75, 23, 0),
        }[ref]
    if ref == "C2":
        return 137, 45, 0
    if ref == "R4":
        return 130, 114, 0
    if ref == "U2":
        return 145, 114, 0
    if ref in {"R5", "R6"}:
        return (160 if ref == "R5" else 164), 62, 0
    if ref == "R17":
        return 115, 120, 0
    if ref in {"U3", "C3", "R7", "C4", "R8", "R9", "R10", "C5", "C6", "R11", "U4", "C7"}:
        return {
            "U3": (57, 122, 0), "C3": (63, 118, 0), "R7": (58, 118, 0),
            "C4": (68, 118, 0), "R8": (48, 125, 0), "R9": (53, 129, 0),
            "R10": (68, 132, 0), "C5": (49, 132, 0), "C6": (52, 136, 0),
            "R11": (60, 136, 0), "U4": (76, 136, 0), "C7": (82, 138, 0),
        }[ref]
    if ref in {"U5", "C8", "R12", "C9", "R13", "R14", "R15", "C10", "C11", "R16", "U6", "C12"}:
        return {
            "U5": (183, 122, 0), "C8": (177, 118, 0), "R12": (182, 118, 0),
            "C9": (172, 118, 0), "R13": (192, 125, 0), "R14": (187, 129, 0),
            "R15": (172, 132, 0), "C10": (191, 132, 0), "C11": (174, 136, 0),
            "R16": (183, 136, 0), "U6": (164, 136, 0), "C12": (158, 138, 0),
        }[ref]
    if ref == "U7":
        return 111, 130, 90
    if ref == "U8":
        return 130, 130, 90

    for port, refs in port_groups.items():
        if ref not in refs:
            continue
        x = PORT_START + PORT_PITCH * (port - 1)
        if value.startswith("USB-C OUT"):
            return x, 186.9, 0
        if value.startswith("TPS25810"):
            return x, 169, 0
        if value.startswith("G6K-2F-Y"):
            return x + 4.5, 151, 0
        if value.startswith("150uF"):
            return x - 8.5, 169, 0
        if value == "100nF" and int(ref[1:]) == 14 + 3 * (port - 1):
            return x + 7.0, 165, 0
        if value.startswith("10uF"):
            return x + 4.5, 178.5, 0
        if value.startswith("100k"):
            return x + 4.5, 143, 0
        if value == "10k":
            return x - 4.5, 143, 0

    raise RuntimeError(f"No explicit placement for {ref} ({value})")


def add_zone(board, net, layer, points, clearance=0.35, priority=0):
    zone = pcbnew.ZONE(board)
    zone.SetNet(net)
    zone.SetLayer(layer)
    zone.SetLocalClearance(pcbnew.FromMM(clearance))
    zone.SetThermalReliefGap(pcbnew.FromMM(0.3))
    zone.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.4))
    zone.SetAssignedPriority(priority)
    zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    outline = zone.Outline()
    outline.NewOutline()
    for x, y in points:
        outline.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
    board.Add(zone)


def add_rect_zone(board, net, layer, left, top, right, bottom, priority=0):
    add_zone(board, net, layer, [(left, top), (right, top), (right, bottom), (left, bottom)], priority=priority)


def add_track(board, net, start, end, width, layer=pcbnew.F_Cu):
    track = pcbnew.PCB_TRACK(board)
    track.SetStart(v(*start))
    track.SetEnd(v(*end))
    track.SetWidth(pcbnew.FromMM(width))
    track.SetLayer(layer)
    track.SetNet(net)
    board.Add(track)


def add_via(board, net, x, y, diameter=0.9, drill=0.4):
    via = pcbnew.PCB_VIA(board)
    via.SetViaType(pcbnew.VIATYPE_THROUGH)
    via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    via.SetPosition(v(x, y))
    via.SetWidth(pcbnew.FromMM(diameter))
    via.SetDrill(pcbnew.FromMM(drill))
    via.SetNet(net)
    board.Add(via)


def main():
    data = json.loads((ROOT / "netlist.json").read_text())
    assert sum(p["value"].startswith("USB-C OUT") for p in data["parts"]) == 10
    assert sum(p["value"].startswith("TPS25810") for p in data["parts"]) == 10
    assert sum(p["value"].startswith("G6K-2F-Y") for p in data["parts"]) == 10
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(4)
    board.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(1.6))

    net_items = {}
    for name in sorted(n["name"] for n in data["nets"]):
        item = pcbnew.NETINFO_ITEM(board, name)
        board.Add(item)
        net_items[name] = item

    net_names_by_ref = {}
    for net in data["nets"]:
        for pin in net["pins"]:
            net_names_by_ref.setdefault(pin["ref"], set()).add(net["name"])

    port_groups = {n: set() for n in range(1, 11)}
    for port in port_groups:
        prefixes = (f"PORT_{port}_", f"USB{port}_")
        for ref, names in net_names_by_ref.items():
            if any(name.startswith(prefixes) or name == f"COIL_PORT_{port}" or name.endswith(f"_PORT_{port}") for name in names):
                if not ref.startswith("U7") and not ref.startswith("U8"):
                    port_groups[port].add(ref)
        port_groups[port].update({f"C{13 + 3 * (port - 1)}", f"C{14 + 3 * (port - 1)}"})

    footprints = {}
    expected_pads = {}
    for net in data["nets"]:
        for pin in net["pins"]:
            expected_pads.setdefault(pin["ref"], {}).setdefault(pin["pin"], net["name"])

    visible_refs = {"J1", "J2", "J3", "JP1", "PS1", "U1", "U2", "U3", "U4", "U5", "U6", "U7", "U8"}
    visible_refs.update(f"K{n}" for n in range(1, 11))
    for part in data["parts"]:
        library, name = part["footprint"].split(":", 1)
        directory, name = footprint_file(library, name)
        footprint = pcbnew.FootprintLoad(str(directory), name)
        if footprint is None:
            raise RuntimeError(f"Could not load footprint {part['footprint']}")
        footprint.SetReference(part["ref"])
        footprint.SetValue(part["value"])
        footprint.Value().SetVisible(False)
        footprint.Reference().SetVisible(part["ref"] in visible_refs)
        x, y, rotation = position_for(part, port_groups)
        footprint.SetPosition(v(x, y))
        footprint.SetOrientationDegrees(rotation)
        pads = {pad.GetNumber(): pad for pad in footprint.Pads() if pad.GetNumber()}
        missing = set(expected_pads.get(part["ref"], {})) - set(pads)
        if missing:
            raise RuntimeError(f"{part['ref']} footprint is missing pads {sorted(missing)}")
        for number, net_name in expected_pads.get(part["ref"], {}).items():
            pads[number].SetNet(net_items[net_name])
        board.Add(footprint)
        footprints[part["ref"]] = footprint

    assert len(footprints) == len(data["parts"])

    def pad(ref, number):
        return next(pad for pad in footprints[ref].Pads() if pad.GetNumber() == str(number))

    def xy(item):
        position = item.GetPosition()
        return pcbnew.ToMM(position.x), pcbnew.ToMM(position.y)

    # Escape the module mounting hole, then carry converter current on a broad inner-layer pour.
    module_output = xy(pad("PS1", 8))
    module_escape = (112.0, module_output[1])
    module_vias = [(110.4, 110.2), (111.5, 110.2), (112.6, 110.2), (113.7, 110.2)]
    add_track(board, net_items["5V_MODULE"], module_output, module_escape, 1.8)
    add_track(board, net_items["5V_MODULE"], module_escape, (112.0, 110.2), 1.8)
    add_track(board, net_items["5V_MODULE"], module_vias[0], module_vias[-1], 1.8)
    for x, y in module_vias:
        add_via(board, net_items["5V_MODULE"], x, y)

    shunt_input = xy(pad("R4", 1))
    shunt_vias = [(125.4, 116.5), (126.5, 116.5), (127.6, 116.5), (128.7, 116.5)]
    add_track(board, net_items["5V_MODULE"], shunt_input, shunt_vias[2], 1.5)
    add_track(board, net_items["5V_MODULE"], shunt_vias[0], shunt_vias[-1], 1.5)
    for x, y in shunt_vias:
        add_via(board, net_items["5V_MODULE"], x, y)
    add_track(board, net_items["5V_MODULE"], module_vias[2], shunt_vias[2], 4.0, pcbnew.In2_Cu)

    # Transfer the measured system rail onto its inner-layer copper bus through four vias.
    system_pad = xy(pad("R4", 2))
    system_vias = [(131.3, 119.2), (132.4, 119.2), (133.5, 119.2), (134.6, 119.2)]
    add_track(board, net_items["5V_SYS"], system_pad, system_vias[2], 1.0)
    add_track(board, net_items["5V_SYS"], system_vias[0], system_vias[-1], 1.0)
    for x, y in system_vias:
        add_via(board, net_items["5V_SYS"], x, y)

    # Feed the 3 A PD input and switched converter input through wide copper and via arrays.
    for ref, pin, net_name, via_row, escape in (
        ("Q1", 2, "PD_VBUS_20V", [(85.3, 34.5), (86.4, 34.5)], (85.85, 34.5)),
        ("Q1", 3, "PD_VBUS_SW", [(91.6, 32.5), (92.7, 32.5)], (92.15, 32.5)),
    ):
        add_track(board, net_items[net_name], xy(pad(ref, pin)), escape, 1.2)
        add_track(board, net_items[net_name], via_row[0], via_row[-1], 1.2)
        for via_x, via_y in via_row:
            add_via(board, net_items[net_name], via_x, via_y)

    # Give each 4 A bank a short, broad connection from its eFuse to its sense shunt.
    for efuse, shunt, raw_net in (("U3", "R11", "5V_BANK_A_RAW"), ("U5", "R16", "5V_BANK_B_RAW")):
        source = xy(pad(efuse, 6))
        target = xy(pad(shunt, 1))
        escape_x = source[0] + 2.5
        escape = (escape_x, source[1] + 0.8)
        add_track(board, net_items[raw_net], source, escape, 0.15)
        if efuse == "U3":
            lower = (escape_x, 134.0)
            # The monitor input is a high-impedance sense branch, not part of the load-current path.
            add_track(board, net_items[raw_net], escape, xy(pad("U4", 1)), 0.2)
            add_track(board, net_items[raw_net], escape, lower, 1.2)
            add_track(board, net_items[raw_net], lower, target, 1.2)
        else:
            bend = (escape_x, 125.0)
            run = (184.0, 130.0)
            lower = (target[0], 134.0)
            add_track(board, net_items[raw_net], escape, bend, 1.2)
            add_track(board, net_items[raw_net], bend, run, 1.2)
            add_track(board, net_items[raw_net], run, lower, 1.2)
            add_track(board, net_items[raw_net], lower, target, 1.2)

    # Use a separate 2 oz copper path for each 1.5 A USB-C VBUS output.
    for port in range(1, 11):
        source = next(
            p["ref"] for p in data["parts"]
            if p["value"].startswith("TPS25810") and p["value"].endswith(f"port {port}")
        )
        x = PORT_START + PORT_PITCH * (port - 1)
        output_net = net_items[f"USB{port}_VBUS"]
        via_row = [(x + 2.4, 172.5), (x + 3.6, 172.5)]
        for number in (14, 15):
            source_pad = xy(pad(source, number))
            add_track(board, output_net, source_pad, (x + 3.0, source_pad[1]), 0.2)
        add_track(board, output_net, (x + 3.0, 168.25), (x + 3.0, 172.5), 0.8)
        add_track(board, output_net, via_row[0], via_row[1], 0.8)
        for via_x, via_y in via_row:
            add_via(board, output_net, via_x, via_y)

        # Bring the B.Cu VBUS plane back to both connector VBUS pads and output capacitor.
        connector_vias = [(x - 2.4, 181.5), (x + 2.4, 181.5)]
        for via_x, via_y in connector_vias:
            add_via(board, output_net, via_x, via_y, diameter=0.7, drill=0.3)
            add_track(board, output_net, (via_x, via_y), (via_x, 183.22), 0.45)
        capacitor = f"C{15 + 3 * (port - 1)}"
        capacitor_pad = xy(pad(capacitor, 1))
        capacitor_via = (x + 3.0, 180.0)
        add_track(board, output_net, capacitor_pad, capacitor_via, 0.45)
        add_via(board, output_net, *capacitor_via, diameter=0.7, drill=0.3)

    edge = pcbnew.PCB_SHAPE(board)
    edge.SetShape(pcbnew.SHAPE_T_RECT)
    edge.SetStart(v(0, 0))
    edge.SetEnd(v(WIDTH, HEIGHT))
    edge.SetLayer(pcbnew.Edge_Cuts)
    edge.SetWidth(pcbnew.FromMM(0.05))
    board.Add(edge)

    silk = pcbnew.PCB_TEXT(board)
    silk.SetText("USB-C POWER HUB V2  |  10 x 5V / 1.5A")
    silk.SetPosition(v(120, 10))
    silk.SetLayer(pcbnew.F_SilkS)
    silk.SetTextSize(v(2.0, 2.0))
    silk.SetTextThickness(pcbnew.FromMM(0.25))
    board.Add(silk)
    input_label = pcbnew.PCB_TEXT(board)
    input_label.SetText("20V PD IN")
    input_label.SetPosition(v(55, 11))
    input_label.SetLayer(pcbnew.F_SilkS)
    input_label.SetTextSize(v(1.2, 1.2))
    input_label.SetTextThickness(pcbnew.FromMM(0.18))
    board.Add(input_label)
    for port in range(1, 11):
        label = pcbnew.PCB_TEXT(board)
        label.SetText(str(port))
        label.SetPosition(v(PORT_START + PORT_PITCH * (port - 1), 180))
        label.SetLayer(pcbnew.F_SilkS)
        label.SetTextSize(v(1.0, 1.0))
        label.SetTextThickness(pcbnew.FromMM(0.16))
        board.Add(label)

    ground = net_items["GND"]
    primary_ground = net_items["VIN_GND"]
    bank_a = net_items["5V_BANK_A"]
    bank_b = net_items["5V_BANK_B"]
    for layer in (pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
        add_rect_zone(board, ground, layer, 0, 108, WIDTH, HEIGHT)
    add_rect_zone(board, primary_ground, pcbnew.In1_Cu, 0, 0, 145, 50)
    add_rect_zone(board, net_items["PD_VBUS_20V"], pcbnew.B_Cu, 45, 0, 88.5, 36)
    add_rect_zone(board, net_items["PD_VBUS_SW"], pcbnew.B_Cu, 90, 29, 145, 57)
    add_rect_zone(board, net_items["5V_MODULE"], pcbnew.In2_Cu, 110, 108, 129, 118, priority=10)
    add_rect_zone(board, net_items["5V_SYS"], pcbnew.B_Cu, 0, 119, WIDTH, 132, priority=5)
    add_rect_zone(board, bank_a, pcbnew.B_Cu, 0, 135.5, 119, HEIGHT, priority=6)
    add_rect_zone(board, bank_b, pcbnew.B_Cu, 121, 135.5, WIDTH, HEIGHT, priority=6)
    for port in range(1, 11):
        x = PORT_START + PORT_PITCH * (port - 1)
        add_rect_zone(board, net_items[f"USB{port}_VBUS"], pcbnew.B_Cu, x - 4.5, 171, x + 4.5, 185, priority=7)

    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    pcbnew.SaveBoard(str(BOARD_PATH), board)
    print(f"Wrote {BOARD_PATH.name}: {len(footprints)} footprints, {len(net_items)} nets, 4 copper layers")


if __name__ == "__main__":
    main()

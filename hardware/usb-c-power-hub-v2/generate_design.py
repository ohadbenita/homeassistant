#!/usr/bin/env python3
"""Generate the USB-C Power Hub V2 KiCad schematic and connectivity manifest."""

import json
from pathlib import Path

from skidl import KICAD, Net, Part, SchLib, set_default_tool
from skidl.pin import pin_types


ROOT = Path(__file__).resolve().parent
default_circuit = __import__("builtins").default_circuit
set_default_tool(KICAD)
custom = SchLib(filename=str(ROOT / "sym" / "Usb_C_Power_Hub.kicad_sym"), tool=KICAD)
libraries = {}
named_nets = {}
pending_connections = {}


def net(name):
    if name not in named_nets:
        named_nets[name] = Net(name)
    return named_nets[name]


def part(lib, symbol, value, footprint=None):
    if isinstance(lib, str):
        if lib not in libraries:
            libraries[lib] = SchLib(filename=lib, tool=KICAD)
        lib = libraries[lib]
    p = Part(lib=lib, name=symbol)
    p.value = value
    if footprint:
        p.footprint = footprint
    return p


def resistor(value, footprint="Resistor_SMD:R_0603_1608Metric"):
    return part("Device", "R", value, footprint)


def capacitor(value, footprint="Capacitor_SMD:C_0603_1608Metric"):
    return part("Device", "C", value, footprint)


def connect(p, number, net):
    if not isinstance(net, Net):
        raise TypeError(f"connect() expects a named Net, got {type(net).__name__}")
    pending_connections.setdefault(net.name, (net, []))[1].append(p[str(number)])


def no_connect(p, number):
    p[str(number)].func = pin_types.NOCONNECT


gnd = net("GND")
vin_gnd = net("VIN_GND")
pd_vbus = net("PD_VBUS_20V")
pd_sw = net("PD_VBUS_SW")
five_v_module = net("5V_MODULE")
five_v_sys = net("5V_SYS")
five_v_a_raw = net("5V_BANK_A_RAW")
five_v_a = net("5V_BANK_A")
five_v_b_raw = net("5V_BANK_B_RAW")
five_v_b = net("5V_BANK_B")
three_v3 = net("3V3")
i2c_sda = net("I2C_SDA")
i2c_scl = net("I2C_SCL")
port_fault_l = net("PORT_FAULT_L")
bank_a_fault_l = net("BANK_A_FAULT_L")
bank_b_fault_l = net("BANK_B_FAULT_L")
devkit_vin = net("DEVKIT_VIN")
gpio_by_port = ["GPIO16", "GPIO17", "GPIO18", "GPIO19", "GPIO23", "GPIO25", "GPIO26", "GPIO27", "GPIO32", "GPIO33"]


def gpio_net(port):
    return net(f"{gpio_by_port[port - 1]}_PORT_{port}")


def coil_net(port):
    return net(f"COIL_PORT_{port}")

# USB-PD sink input. The strap requests 20 V and limits the contract to 3 A.
pd_in = part("Connector", "USB_C_Receptacle_USB2.0_16P", "USB-C PD input, 20V/3A")
pd_in.footprint = "Power_Hub:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal"
usb_pd = part("Interface_USB", "HUSB238_xxxDD", "HUSB238 (20V / 3A strap)")
r_iset = resistor("22.6k 1%")
r_gate = resistor("10R")
r_gate_pullup = resistor("49.9k 1%")
d_gate_clamp = part("Device", "D_Zener", "10V VGS clamp", "Diode_SMD:D_SOD-123")
q_pd = part("Transistor_FET", "Q_PMOS_GSD", "AO3401A", "Package_TO_SOT_SMD:SOT-23")
c_pd_ic = capacitor("1uF 25V")
c_pd_bulk = capacitor("10uF 35V", "Capacitor_SMD:C_1210_3225Metric")
connect(usb_pd, 1, pd_vbus)
pd_cc1, pd_cc2 = net("PD_CC1"), net("PD_CC2")
no_connect(usb_pd, 2)
no_connect(usb_pd, 3)
connect(usb_pd, 4, pd_cc1)
connect(usb_pd, 5, pd_cc2)
for pin in ("A4", "A9", "B4", "B9"):
    connect(pd_in, pin, pd_vbus)
for pin in ("A1", "A12", "B1", "B12", "SH"):
    connect(pd_in, pin, vin_gnd)
for pin in ("A6", "B6", "A7", "B7"):
    no_connect(pd_in, pin)
connect(pd_in, "A5", pd_cc1)
connect(pd_in, "B5", pd_cc2)
for pin in ("A8", "B8"):
    no_connect(pd_in, pin)
for pin in (6, 7, 8):
    no_connect(usb_pd, pin)
connect(usb_pd, 10, net("PD_GATE_DRIVER"))
connect(usb_pd, 11, vin_gnd)
pd_iset = net("PD_ISET")
connect(usb_pd, 9, pd_iset)
connect(r_iset, 1, pd_iset)
connect(r_iset, 2, vin_gnd)
connect(r_gate, 1, net("PD_GATE_DRIVER"))
connect(r_gate, 2, net("PD_GATE"))
connect(r_gate_pullup, 1, pd_vbus)
connect(r_gate_pullup, 2, net("PD_GATE"))
connect(d_gate_clamp, 1, pd_vbus)  # Cathode at source, clamps negative VGS.
connect(d_gate_clamp, 2, net("PD_GATE"))
connect(q_pd, 1, net("PD_GATE"))
connect(q_pd, 2, pd_vbus)
connect(q_pd, 3, pd_sw)
connect(c_pd_ic, 1, pd_vbus)
connect(c_pd_ic, 2, vin_gnd)
connect(c_pd_bulk, 1, pd_sw)
connect(c_pd_bulk, 2, vin_gnd)

# Board-mount isolated 5 V / 10 A converter.
converter = part(custom, "VQE50W_Q24_S5", "VQE50W-Q24-S5, 50W isolated")
connect(converter, 1, pd_sw)
connect(converter, 2, pd_sw)
connect(converter, 3, vin_gnd)
connect(converter, 4, gnd)
connect(converter, 5, gnd)
no_connect(converter, 6)
connect(converter, 7, five_v_sys)
connect(converter, 8, five_v_module)

# Main and per-bank shunts; system sensing includes the ESP32 and relay overhead.
r_sys_shunt = resistor("5mR 2W 1%", "Resistor_SMD:R_2512_6332Metric")
connect(r_sys_shunt, 1, five_v_module)
connect(r_sys_shunt, 2, five_v_sys)

# ESP32 DevKit shield sockets use the exact 30-pin socket footprint from Zat V2.
row_a = part("Connector_Generic", "Conn_01x15", "ESP32 DevKit row A")
row_a.footprint = "Zat_Shield:ESP32_DevKit_1x15_Socket"
row_b = part("Connector_Generic", "Conn_01x15", "ESP32 DevKit row B")
row_b.footprint = "Zat_Shield:ESP32_DevKit_1x15_Socket"
connect(row_a, 1, three_v3)
connect(row_a, 2, gnd)
connect(row_a, 6, gpio_net(1))
connect(row_a, 7, gpio_net(2))
connect(row_a, 9, gpio_net(3))
connect(row_a, 10, gpio_net(4))
connect(row_a, 11, i2c_sda)
connect(row_a, 14, i2c_scl)
connect(row_a, 15, gpio_net(5))
connect(row_b, 1, devkit_vin)
connect(row_b, 2, gnd)
connect(row_b, 3, port_fault_l)
connect(row_b, 6, gpio_net(8))
connect(row_b, 7, gpio_net(7))
connect(row_b, 8, gpio_net(6))
connect(row_b, 9, gpio_net(10))
connect(row_b, 10, gpio_net(9))
connect(row_b, 11, bank_b_fault_l)
connect(row_b, 12, bank_a_fault_l)
for pin in (3, 4, 5, 8, 12, 13):
    no_connect(row_a, pin)
for pin in (4, 5, 13, 14, 15):
    no_connect(row_b, pin)

# Solder-open link isolates DevKit VIN while USB programming to prevent back-feed.
vin_link = part("Jumper", "SolderJumper_2_Open", "OPEN for USB programming", "Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm")
connect(vin_link, 1, five_v_sys)
connect(vin_link, 2, devkit_vin)

# Three INA219 measurements: complete 5 V rail and each protected bank.
sys_mon = part("Sensor_Energy", "INA219AxDCN", "INA219 total rail 0x40")
sys_mon.footprint = "Package_TO_SOT_SMD:SOT-23-8"
connect(sys_mon, 1, five_v_module)
connect(sys_mon, 2, five_v_sys)
connect(sys_mon, 3, gnd)
connect(sys_mon, 4, three_v3)
connect(sys_mon, 5, i2c_scl)
connect(sys_mon, 6, i2c_sda)
connect(sys_mon, 7, gnd)
connect(sys_mon, 8, gnd)

r_sda = resistor("4.7k 1%")
r_scl = resistor("4.7k 1%")
connect(r_sda, 1, three_v3)
connect(r_sda, 2, i2c_sda)
connect(r_scl, 1, three_v3)
connect(r_scl, 2, i2c_scl)

for bank, raw, output, fault, address, a0, a1 in (
    ("A", five_v_a_raw, five_v_a, bank_a_fault_l, "0x41", three_v3, gnd),
    ("B", five_v_b_raw, five_v_b, bank_b_fault_l, "0x42", gnd, three_v3),
):
    efuse = part(custom, "TPS259470ARPW", "TPS259470ARPW 4.0A bank eFuse", "Package_DFN_QFN:Texas_RPU0010A_VQFN-HR-10_2x2mm_P0.5mm")
    connect(efuse, 1, five_v_sys)
    connect(efuse, 2, net(f"BANK_{bank}_OVLO"))
    no_connect(efuse, 3)
    connect(efuse, 4, fault)
    connect(efuse, 5, five_v_sys)
    connect(efuse, 6, raw)
    # Slow bank start-up to charge the five 150uF source-controller input capacitors.
    c_dvdt = capacitor("4.7nF")
    connect(efuse, 7, net(f"BANK_{bank}_DVDT"))
    connect(c_dvdt, 1, net(f"BANK_{bank}_DVDT"))
    connect(c_dvdt, 2, gnd)
    connect(efuse, 8, gnd)
    r_ilm = resistor("825R 1%")
    connect(efuse, 9, net(f"BANK_{bank}_ILM"))
    connect(r_ilm, 1, net(f"BANK_{bank}_ILM"))
    connect(r_ilm, 2, gnd)
    c_itimer = capacitor("2.2nF")
    connect(efuse, 10, net(f"BANK_{bank}_ITIMER"))
    connect(c_itimer, 1, net(f"BANK_{bank}_ITIMER"))
    connect(c_itimer, 2, gnd)
    r_ovlo_hi = resistor("374k 1%")
    r_ovlo_lo = resistor("100k 1%")
    connect(r_ovlo_hi, 1, five_v_sys)
    connect(r_ovlo_hi, 2, net(f"BANK_{bank}_OVLO"))
    connect(r_ovlo_lo, 1, net(f"BANK_{bank}_OVLO"))
    connect(r_ovlo_lo, 2, gnd)
    r_fault_pull = resistor("10k 1%")
    connect(r_fault_pull, 1, three_v3)
    connect(r_fault_pull, 2, fault)
    c_in = capacitor("100nF")
    connect(c_in, 1, five_v_sys)
    connect(c_in, 2, gnd)
    c_bulk = capacitor("47uF 10V", "Capacitor_SMD:C_1210_3225Metric")
    connect(c_bulk, 1, raw)
    connect(c_bulk, 2, gnd)
    shunt = resistor("10mR 1W 1%", "Resistor_SMD:R_2512_6332Metric")
    connect(shunt, 1, raw)
    connect(shunt, 2, output)
    bank_mon = part("Sensor_Energy", "INA219AxDCN", f"INA219 bank {bank} {address}")
    connect(bank_mon, 1, raw)
    connect(bank_mon, 2, output)
    connect(bank_mon, 3, gnd)
    connect(bank_mon, 4, three_v3)
    connect(bank_mon, 5, i2c_scl)
    connect(bank_mon, 6, i2c_sda)
    connect(bank_mon, 7, a0)
    connect(bank_mon, 8, a1)
    c_sensor = capacitor("100nF")
    connect(c_sensor, 1, three_v3)
    connect(c_sensor, 2, gnd)

# ESP32's 3V3 output also supplies the low-current controller logic.
for power_net in (three_v3, five_v_sys, vin_gnd, pd_vbus, pd_sw, five_v_a, five_v_b):
    flag = part("power", "PWR_FLAG", "PWR_FLAG")
    connect(flag, 1, power_net)

# Wired-OR port fault input with an external pull-up (GPIO13).
r_port_fault_pull = resistor("4.7k 1%")
connect(r_port_fault_pull, 1, three_v3)
connect(r_port_fault_pull, 2, port_fault_l)

uln_a = part("Transistor_Array", "ULN2803A", "ULN2803A, ports 1-8", "Package_SO:SOIC-18W_7.5x11.6mm_P1.27mm")
uln_b = part("Transistor_Array", "ULN2803A", "ULN2803A, ports 9-10", "Package_SO:SOIC-18W_7.5x11.6mm_P1.27mm")
for uln in (uln_a, uln_b):
    connect(uln, 9, gnd)
    connect(uln, 10, five_v_sys)
for idx in range(8):
    connect(uln_a, idx + 1, gpio_net(idx + 1))
    connect(uln_a, 18 - idx, coil_net(idx + 1))
for idx in range(2):
    connect(uln_b, idx + 1, gpio_net(idx + 9))
    connect(uln_b, 18 - idx, coil_net(idx + 9))
for idx in range(2, 8):
    no_connect(uln_b, idx + 1)
    no_connect(uln_b, 18 - idx)

for port in range(1, 11):
    bank_net = five_v_a if port <= 5 else five_v_b
    tps = part("Interface_USB", "TPS25810RVC", f"TPS25810 5V 1.5A source, port {port}")
    tps.footprint = "Package_DFN_QFN:Texas_RVC0020A_WQFN-20-1EP_3x4mm_P0.5mm_EP1.6x2.6mm"
    conn = part("Connector", "USB_C_Receptacle_USB2.0_16P", f"USB-C OUT {port}, 5V-only")
    conn.footprint = "Power_Hub:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal"
    relay = part("Relay", "Relay_DPDT", f"G6K-2F-Y DC5, port {port}", "Relay_SMD:Relay_DPDT_Omron_G6K-2F-Y")
    cc1_source = net(f"PORT_{port}_CC1_SOURCE")
    cc2_source = net(f"PORT_{port}_CC2_SOURCE")
    connect(tps, 1, port_fault_l)
    for pin in (2, 3, 4):
        connect(tps, pin, bank_net)
    connect(tps, 5, three_v3)
    connect(tps, 6, three_v3)
    connect(tps, 7, three_v3)
    connect(tps, 8, gnd)
    r_ref = resistor("100k 1%")
    ref_rtn = net(f"PORT_{port}_REF_RTN")
    ref = net(f"PORT_{port}_REF")
    connect(tps, 9, ref_rtn)
    connect(tps, 10, ref)
    connect(r_ref, 1, ref_rtn)
    connect(r_ref, 2, ref)
    connect(tps, 11, cc1_source)
    connect(tps, 12, gnd)
    connect(tps, 13, cc2_source)
    vbus_out = net(f"USB{port}_VBUS")
    connect(tps, 14, vbus_out)
    connect(tps, 15, vbus_out)
    connect(tps, 21, gnd)
    for pin in (16, 17, 18, 19, 20):
        no_connect(tps, pin)
    # Normally-open contacts expose Rp only while the ESPHome relay is enabled.
    connect(relay, 14, cc1_source)
    connect(relay, 24, cc2_source)
    connect(relay, 11, net(f"USB{port}_CC1"))
    connect(relay, 21, net(f"USB{port}_CC2"))
    no_connect(relay, 12)
    no_connect(relay, 22)
    connect(relay, "A1", five_v_sys)
    connect(relay, "A2", coil_net(port))
    input_pulldown = resistor("10k")
    connect(input_pulldown, 1, gpio_net(port))
    connect(input_pulldown, 2, gnd)
    connect(conn, "A5", net(f"USB{port}_CC1"))
    connect(conn, "B5", net(f"USB{port}_CC2"))
    for pin in ("A4", "A9", "B4", "B9"):
        connect(conn, pin, vbus_out)
    for pin in ("A1", "A12", "B1", "B12", "SH"):
        connect(conn, pin, gnd)
    for pin in ("A6", "A7", "B6", "B7", "A8", "B8"):
        no_connect(conn, pin)
    c_input_bulk = capacitor("150uF 6.3V low ESR", "Capacitor_SMD:CP_Elec_6.3x5.8")
    connect(c_input_bulk, 1, bank_net)
    connect(c_input_bulk, 2, gnd)
    c_input_decouple = capacitor("100nF")
    connect(c_input_decouple, 1, bank_net)
    connect(c_input_decouple, 2, gnd)
    c_output = capacitor("10uF 10V", "Capacitor_SMD:C_1206_3216Metric")
    connect(c_output, 1, vbus_out)
    connect(c_output, 2, gnd)

for target_net, pins in pending_connections.values():
    target_net.connect(*pins)

parts = [
    {"ref": p.ref, "value": p.value, "footprint": p.footprint}
    for p in default_circuit.parts
    if p.footprint
]
nets = []
for n in default_circuit.nets:
    pins = [
        {"ref": pin.part.ref, "pin": str(pin.num)}
        for pin in n.pins
        if pin.part.footprint
    ]
    if pins:
        nets.append({"name": n.name, "pins": pins})
(ROOT / "netlist.json").write_text(json.dumps({"parts": parts, "nets": nets}, indent=2) + "\n")

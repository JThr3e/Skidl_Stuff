#!/usr/bin/env python3
import os

WSL_KICAD_PATH = "/mnt/c/Program Files/KiCad/9.0/share/kicad"
WIN_KICAD_PATH = "C:\\Program Files\\KiCad\\9.0\\share\\kicad"

KICAD_PATH = WSL_KICAD_PATH
SYM_PATH = f"{KICAD_PATH}/symbols"

from skidl import Part, Net, generate_netlist, SchLib, KICAD9

Device_lib = SchLib(f"{SYM_PATH}/Device.kicad_sym", tool=KICAD9)
FET_lib = SchLib(f"{SYM_PATH}/Transistor_FET.kicad_sym", tool=KICAD9)
Conn_lib = SchLib(f"{SYM_PATH}/Connector_Generic.kicad_sym", tool=KICAD9)

res = Device_lib["R"]()
res.value = "1k"
res.footprint = "Resistor_SMD:R_0805_2012Metric"

res2 = Device_lib["R"]()
res2.value = "1k"
res2.footprint = "Resistor_SMD:R_0805_2012Metric"

q1 = FET_lib["2N7000"]()
q1.footprint = "Package_TO_SOT_THT:TO-92_Inline"

q2 = FET_lib["2N7000"]()
q2.footprint = "Package_TO_SOT_THT:TO-92_Inline"

led = Device_lib["LED"]()
led.footprint = "LED_THT:LED_D5.0mm"

conn = Conn_lib["Conn_01x10"]()
conn.footprint = "Connector_PinSocket_2.54mm:PinSocket_1x10_P2.54mm_Vertical"

VCC = Net("VCC")
GND = Net("GND")
IN = Net("IN")
OUT = Net("OUT")

res[1] += VCC
res[2] += OUT
q1["G"] += IN
q1["D"] += OUT
q1["S"] += GND

res2[1] += VCC
res2[2] += led[2]
q2["G"] += OUT
q2["S"] += GND
led[1] += q2["D"]

conn[1] += VCC
conn[2] += GND
conn[3] += IN
conn[4] += OUT

generate_netlist()
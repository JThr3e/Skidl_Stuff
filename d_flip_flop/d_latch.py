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

r1 = Device_lib["R"]()
r1.value = "1k"
r1.footprint = "Resistor_SMD:R_0805_2012Metric"

r2 = Device_lib["R"]()
r2.value = "1k"
r2.footprint = "Resistor_SMD:R_0805_2012Metric"

r3 = Device_lib["R"]()
r3.value = "1k"
r3.footprint = "Resistor_SMD:R_0805_2012Metric"

q1 = FET_lib["2N7000"]()
q1.footprint = "Package_TO_SOT_THT:TO-92_Inline"

q3 = FET_lib["2N7000"]()
q3.footprint = "Package_TO_SOT_THT:TO-92_Inline"

q5 = FET_lib["2N7000"]()
q5.footprint = "Package_TO_SOT_THT:TO-92_Inline"

q6 = FET_lib["2N7000"]()
q6.footprint = "Package_TO_SOT_THT:TO-92_Inline"

q7 = FET_lib["2N7000"]()
q7.footprint = "Package_TO_SOT_THT:TO-92_Inline"

q8 = FET_lib["2N7000"]()
q8.footprint = "Package_TO_SOT_THT:TO-92_Inline"

conn = Conn_lib["Conn_01x10"]()
conn.footprint = "Connector_PinSocket_2.54mm:PinSocket_1x10_P2.54mm_Vertical"

VCC = Net("VCC")
GND = Net("GND")
EN = Net("EN")
DATA = Net("DATA")
NOT_EN = Net("NOT_EN")
AOI22_OUT = Net("AOI22_OUT")
OUT = Net("OUT")

r1[1] += VCC
r1[2] += NOT_EN
q1["G"] += EN
q1["D"] += NOT_EN
q1["S"] += GND

r2[1] += VCC
r2[2] += OUT
q3["G"] += AOI22_OUT
q3["D"] += OUT
q3["S"] += GND

r3[1] += VCC
r3[2] += AOI22_OUT

q5["G"] += EN
q5["D"] += AOI22_OUT
q5["S"] += q6["D"]

q6["G"] += DATA
q6["S"] += GND

q7["G"] += NOT_EN
q7["D"] += AOI22_OUT
q7["S"] += q8["D"]

q8["G"] += OUT
q8["S"] += GND

conn[1] += VCC
conn[2] += GND
conn[3] += EN
conn[4] += DATA
conn[5] += OUT

generate_netlist()
#!/usr/bin/env python3
import os

WSL_KICAD_PATH = "/mnt/c/Program Files/KiCad/9.0/share/kicad"
WIN_KICAD_PATH = "C:\\Program Files\\KiCad\\9.0\\share\\kicad"

KICAD_PATH = WSL_KICAD_PATH
SYM_PATH = f"{KICAD_PATH}/symbols"

from skidl import Part, Net, generate_netlist, SchLib, KICAD9, SubCircuit

Device_lib = SchLib(f"{SYM_PATH}/Device.kicad_sym", tool=KICAD9)
FET_lib = SchLib(f"{SYM_PATH}/Transistor_FET.kicad_sym", tool=KICAD9)
Conn_lib = SchLib(f"{SYM_PATH}/Connector_Generic.kicad_sym", tool=KICAD9)

@SubCircuit
def inverter(inp, out, vcc, gnd):
    res = Device_lib["R"]()
    res.value = "1k"
    res.footprint = "Resistor_SMD:R_0805_2012Metric"
    q = FET_lib["2N7000"]()
    q.footprint = "Package_TO_SOT_THT:TO-92_Inline"
    res[1] += vcc
    res[2] += out
    q["G"] += inp
    q["D"] += out
    q["S"] += gnd

@SubCircuit
def aoi22(A, B, C, D, out, vcc, gnd):
    res = Device_lib["R"]()
    res.value = "1k"
    res.footprint = "Resistor_SMD:R_0805_2012Metric"
    res[1] += vcc
    res[2] += out
    q1 = FET_lib["2N7000"]()
    q1.footprint = "Package_TO_SOT_THT:TO-92_Inline"
    q2 = FET_lib["2N7000"]()
    q2.footprint = "Package_TO_SOT_THT:TO-92_Inline"
    q3 = FET_lib["2N7000"]()
    q3.footprint = "Package_TO_SOT_THT:TO-92_Inline"
    q4 = FET_lib["2N7000"]()
    q4.footprint = "Package_TO_SOT_THT:TO-92_Inline"
    q1["G"] += A
    q1["D"] += out
    q1["S"] += q2["D"]
    q2["G"] += B
    q2["S"] += gnd
    q3["G"] += C
    q3["D"] += out
    q3["S"] += q4["D"]
    q4["G"] += D
    q4["S"] += gnd

@SubCircuit
def indicator(inp, vcc, gnd):
    res = Device_lib["R"]()
    res.value = "1k"
    res.footprint = "Resistor_SMD:R_0805_2012Metric"
    q = FET_lib["2N7000"]()
    q.footprint = "Package_TO_SOT_THT:TO-92_Inline"
    led = Device_lib["LED"]()
    led.footprint = "LED_THT:LED_D5.0mm"
    res[1] += vcc
    res[2] += led[2]
    led[1] += q["D"]
    q["S"] += gnd
    q["G"] += inp

@SubCircuit
def d_latch(EN, DATA, OUT, VCC, GND):
    NOT_EN = Net("NOT_EN")
    AOI22_OUT = Net("AOI22_OUT")
    inv1 = inverter(EN, NOT_EN, VCC, GND)
    inv2 = inverter(AOI22_OUT, OUT, VCC, GND)
    aoi = aoi22(EN, DATA, NOT_EN, OUT, AOI22_OUT, VCC, GND)

@SubCircuit
def d_flip_flop(D, CLK, Q, VCC, GND):
    NOT_CLK = Net("NOT_CLK")
    LATCH1_OUT = Net("LATCH1_OUT")
    inv = inverter(CLK, NOT_CLK, VCC, GND)
    latch1 = d_latch(CLK, D, LATCH1_OUT, VCC, GND)
    latch2 = d_latch(NOT_CLK, LATCH1_OUT, Q, VCC, GND)

conn = Conn_lib["Conn_01x10"]()
conn.footprint = "Connector_PinSocket_2.54mm:PinSocket_1x10_P2.54mm_Vertical"

VCC = Net("VCC")
GND = Net("GND")
D = Net("D")
CLK = Net("CLK")
Q = Net("Q")

ff = d_flip_flop(D, CLK, Q, VCC, GND)
ind = indicator(Q, VCC, GND)

conn[1] += VCC
conn[2] += GND
conn[3] += CLK
conn[4] += D
conn[5] += Q

generate_netlist()
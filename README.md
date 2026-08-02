# SKiDL Circuit Design Workflow Guide

## Overview

This guide documents a workflow for designing circuits using [SKiDL](https://github.com/xesscorp/skidl), a Python library that allows you to describe electronic circuits programmatically and generate KiCad netlists.

## Environment Setup

### WSL + Windows Setup

- Development runs on **WSL (Windows Subsystem for Linux)**
- KiCad is installed on **Windows**
- Windows drives are mounted at `/mnt/c/` in WSL
- KiCad libraries are at: `/mnt/c/Program Files/KiCad/9.0/share/kicad/`

### Virtual Environment

```bash
cd /home/jthr3e/side-projects/skidl_circuit_design
python3 -m venv venv
./venv/bin/pip install skidl
```

## Finding KiCad Symbols and Footprints

### Symbol Library Location
```
/mnt/c/Program Files/KiCad/9.0/share/kicad/symbols/
```

### Footprint Library Location
```
/mnt/c/Program Files/KiCad/9.0/share/kicad/footprints/
```

### Finding Specific Symbols

1. **List all symbol libraries:**
```bash
ls /mnt/c/Program Files/KiCad/9.0/share/kicad/symbols/
```

2. **Search for a specific part (e.g., 2N7000):**
```bash
grep -i "2N7000" /mnt/c/Program\ Files/KiCad/9.0/share/kicad/symbols/Transistor_FET.kicad_sym | head -5
```

3. **Find symbol names within a library:**
```python
import re
with open('/mnt/c/Program Files/KiCad/9.0/share/kicad/symbols/Device.kicad_sym', 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()
    symbols = re.findall(r'^\s*\(symbol \"([^\"]+)\"', content, re.MULTILINE)
    print('\n'.join(symbols[:20]))
```

### Finding Specific Footprints

1. **List all footprint libraries:**
```bash
ls /mnt/c/Program Files/KiCad/9.0/share/kicad/footprints/
```

2. **Search for footprint by name:**
```bash
ls /mnt/c/Program Files/KiCad/9.0/share/kicad/footprints/Resistor_SMD.pretty/ | grep 0805
ls /mnt/c/Program Files/KiCad/9.0/share/kicad/footprints/Package_TO_SOT_THT.pretty/ | grep TO-92
```

### Key Libraries Used

| Component | Symbol Library | Footprint Library |
|-----------|---------------|-------------------|
| Resistor (1k) | Device.kicad_sym | Resistor_SMD.pretty |
| 2N7000 NMOS | Transistor_FET.kicad_sym | Package_TO_SOT_THT.pretty |
| LED (5mm THT) | Device.kicad_sym | LED_THT.pretty |
| 1x10 Connector | Connector_Generic.kicad_sym | Connector_PinSocket_2.54mm.pretty |

### Key Footprint Names

| Component | Footprint Name |
|-----------|---------------|
| 0805 SMD Resistor | R_0805_2012Metric |
| TO-92 NMOS (inline) | TO-92_Inline |
| 5mm Through-Hole LED | LED_D5.0mm |
| 1x10 Pin Socket | PinSocket_1x10_P2.54mm_Vertical |

## SKiDL Script Structure

### Basic Template

```python
#!/usr/bin/env python3
import os

# WSL path for script execution
WSL_KICAD_PATH = "/mnt/c/Program Files/KiCad/9.0/share/kicad"
SYM_PATH = f"{WSL_KICAD_PATH}/symbols"

from skidl import Part, Net, generate_netlist, SchLib, KICAD9

# Load symbol libraries
Device_lib = SchLib(f"{SYM_PATH}/Device.kicad_sym", tool=KICAD9)
FET_lib = SchLib(f"{SYM_PATH}/Transistor_FET.kicad_sym", tool=KICAD9)
Conn_lib = SchLib(f"{SYM_PATH}/Connector_Generic.kicad_sym", tool=KICAD9)

# Create parts
res = Device_lib["R"]()
res.value = "1k"
res.footprint = "Resistor_SMD:R_0805_2012Metric"  # Use lib_nickname:footprint_name format

# Create nets
VCC = Net("VCC")
GND = Net("GND")

# Connect components (using += operator)
res[1] += VCC
res[2] += GND

# Generate netlist
generate_netlist()
```

### Key SKiDL Patterns

#### 1. Loading Libraries
```python
lib = SchLib("/full/path/to/library.kicad_sym", tool=KICAD9)
```

#### 2. Instantiating Parts
```python
part = lib["PartName"]()
```

#### 3. Setting Values and Footprints
```python
part.value = "1k"
part.footprint = "Library_nickname:Footprint_name"
```

#### 4. Pin Identification
- **By number:** `part[1]`, `part[2]`
- **By name:** `part["G"]`, `part["D"]`, `part["S"]` (for MOSFETs)
- Use `part.show()` or check symbol documentation to find pin names

#### 5. Connecting Nets
```python
# Method 1: Direct connection
net1 += part["pin_name"]

# Method 2: Multiple connections to same net
res[1] += VCC
res[2] += OUT
```

#### 6. LED Pin Mapping
KiCad's generic LED symbol has:
- Pin 1 = K (Cathode)
- Pin 2 = A (Anode)

This is defined in the symbol's `Sim.Pins` property: `1=K 2=A`

## Path Formats: Windows vs WSL

### Two Path Types

1. **WSL Paths** (for script execution on WSL):
   - Used to access KiCad libraries from Python running on WSL
   - Format: `/mnt/c/Program Files/KiCad/9.0/share/kicad/...`

2. **Windows Paths** (for KiCad on Windows):
   - Used in footprint fields of the netlist
   - Format: `C:\Program Files\KiCad\9.0\share\kicad\...`

### Footprint Field Format

**Use library nicknames, NOT full paths:**

```python
# CORRECT - library nickname format
res.footprint = "Resistor_SMD:R_0805_2012Metric"

# WRONG - full Windows path (will cause import errors)
res.footprint = "C:\\Program Files\\KiCad\\9.0\\share\\kicad\\footprints\\Resistor_SMD.pretty\\R_0805_2012Metric.kicad_mod"
```

### fp-lib-table Requirement

KiCad uses `fp-lib-table` to map library nicknames to actual library paths. Your Windows KiCad installation should already have this configured for the standard libraries.

If needed, create `fp-lib-table` at:
```
C:\Program Files\KiCad\9.0\share\kicad\fp-lib-table
```

Example entries:
```
(fp_lib_table
  (lib (name Resistor_SMD)(type KiCad)(uri "${KICAD9_FOOTPRINT_DIR}/Resistor_SMD.pretty")(options "")(descr ""))
  (lib (name Package_TO_SOT_THT)(type KiCad)(uri "${KICAD9_FOOTPRINT_DIR}/Package_TO_SOT_THT.pretty")(options "")(descr ""))
  (lib (name LED_THT)(type KiCad)(uri "${KICAD9_FOOTPRINT_DIR}/LED_THT.pretty")(options "")(descr ""))
  (lib (name Connector_PinSocket_2.54mm)(type KiCad)(uri "${KICAD9_FOOTPRINT_DIR}/Connector_PinSocket_2.54mm.pretty")(options "")(descr ""))
)
```

## Warnings and How to Address Them

### "Component footprints are not available"
- **Cause:** SKiDL can't find fp-lib-table for automatic footprint lookup
- **Fix:** Not needed if using library nickname format for footprints
- **Ignore:** These warnings don't affect the final netlist

### "Missing tag on [component]"
- **Cause:** SKiDL generates random tags for tracking
- **Fix:** Add meaningful tags if needed, or ignore
- **Result:** Works fine without intervention

### "KICAD9_SYMBOL_DIR environment variable is missing"
- **Cause:** Standard KiCad library search path not set
- **Fix:** Not needed when using explicit SchLib() with full paths
- **Ignore:** These warnings don't affect the final netlist

## Importing Netlist into KiCad

1. Open KiCad on Windows
2. Go to File → Import → Netlist...
3. Select the `.net` file from the WSL path (e.g., `\\wsl.localhost\Ubuntu\home\jthr3e\side-projects\skidl_circuit_design\inverter_test\inverter.net`)
4. KiCad will match symbols and footprints using the library table

## Circuit Example: NMOS Inverter with LED Buffer

### Circuit Topology

```
        R1 (1k)
VCC -----\/\/\/-----+---------- OUT (to connector)
                      |
                     Q1 (2N7000)
                      |G
                      |
IN (to connector) -----+
                      |
                     GND

        R2 (1k)
VCC -----\/\/\/-----+
                      |
                     D1 (LED)
                      |
Q2 (2N7000) ---+------+
   |G          |A     |K
   |           |      |
OUT -----------+------+
   |S          |D     |
   |           |      |
  GND ---------       |
                      |
                     GND
```

### Component Pin Maps

**2N7000 NMOS:**
- Pin 1 = S (Source)
- Pin 2 = G (Gate)
- Pin 3 = D (Drain)

**Generic LED:**
- Pin 1 = K (Cathode)
- Pin 2 = A (Anode)

### Logic Behavior

| IN | Q1 | OUT | Q2 | LED |
|----|----|-----|----|-----|
| HIGH | ON | LOW | OFF | OFF |
| LOW | OFF | HIGH | ON | ON |

## Troubleshooting

### Netlist not importing
- Verify footprint format is `library_nickname:footprint_name`
- Ensure fp-lib-table exists on Windows with the required library entries
- Check that KiCad can find the referenced libraries

### Pin connections wrong
- Check symbol pin definitions using `python3 -c "import skidl; part.show()"`
- For LEDs, verify anode/cathode orientation (Pin 1=K, Pin 2=A in KiCad)

### Script execution fails
- Ensure virtual environment is activated: `./venv/bin/python your_script.py`
- Verify WSL paths are correct and accessible

## Analyzing Generated Netlists

**Always verify the generated netlist against your expected circuit topology.** Code can look correct but have subtle wiring errors.

### Python Script to Analyze Netlist

```python
import re
with open('your_netlist.net', 'r') as f:
    content = f.read()
    
    # Get all components
    comps = re.findall(r'\(ref "(\w+)"\).*?\(value "([^"]+)"\)', content, re.DOTALL)
    print('=== COMPONENTS ===')
    for ref, val in sorted(comps, key=lambda x: (x[1], x[0])):
        print(f'{ref}: {val}')
    
    # Get all nets with their nodes
    print('\n=== NETS ===')
    nets = re.findall(r'\(net\s+\(code \d+\).*?\(node.*?\)\s*\)\s*\)', content, re.DOTALL)
    for n in nets:
        name_match = re.search(r'\(name "([^"]+)"\)', n)
        name = name_match.group(1) if name_match else 'unnamed'
        nodes = re.findall(r'\(ref "(\w+)"\)\s*\(pin "(\d+)"\)', n)
        print(f'{name}: {nodes}')
```

### Common Wiring Mistakes

1. **LED in parallel instead of series:** LED connected from transistor drain to GND bypasses the transistor entirely. Current flows VCC→R→LED→GND when transistor is OFF, not through transistor.

2. **Inverter with extra transistor:** A simple NMOS inverter only needs 1 transistor + 1 pull-up resistor. Two transistors in series creates a source-follower, not an inverter.

3. **Forgetting pull-up resistors on AOI/NOR gates:** The output node needs a pull-up resistor to VCC for the output to go HIGH when all pull-down transistors are OFF.

## Circuit Design Patterns

### NMOS Inverter (1 transistor)
```
VCC → R → OUT
         |
        Q1 (NMOS)
         |
        GND
```
- Input HIGH → Q1 ON → OUT LOW
- Input LOW → Q1 OFF → OUT HIGH (via R)

### NMOS NAND Gate (2 transistors in series)
```
VCC → R → OUT
         |
        Q1
         |
        Q2
         |
        GND
```
- Both inputs HIGH → both ON → OUT LOW
- Either input LOW → corresponding transistor OFF → OUT HIGH
- Logic: OUT = NOT(A AND B) [NAND]

### NMOS NOR Gate (2 transistors in parallel)
```
VCC → R → OUT
         |
    Q1 --+-- Q2
    |         |
   GND      GND
```
- Either input HIGH → corresponding transistor ON → OUT LOW
- Both inputs LOW → both OFF → OUT HIGH
- Logic: OUT = NOT(A OR B) [NOR]

**Note:** These are NMOS pull-down networks. True AND/OR gates require complementary CMOS structures (pMOS pull-up + nMOS pull-down).

### AOI22 Gate (AND-OR-INVERT)
Two NAND branches in parallel, feeding a common node:
```
         R (pull-up)
VCC ---------+
             |
     +-------+-------+
     |               |
    Q1-D            Q3-D
    Q1-S            Q3-S
     |               |
    Q2-D            Q4-D
     |               |
    GND            GND
```
- AOI22_OUT = NOT( (A AND B) OR (C AND D) )
- When either (A&B) HIGH or (C&D) HIGH → corresponding branch conducts → AOI22_OUT LOW
- Otherwise → AOI22_OUT HIGH (via pull-up)
- Equivalent to: NOR( NAND(A,B), NAND(C,D) )

### D Latch Structure
```
EN ──→ Inverter1 ──→ NOT_EN ──┐
                              │
DATA ──┬──→ AOI22 ──→ AOI22_OUT ──→ Inverter2 ──→ OUT
       │       ↑                    ↑
       │       │                    │
OUT ───┴───────┘                    │
   (feedback)                       │
                                    │
       GND ←────────────────────────┘
```

### LED Current Direction
```
Current flows: VCC → R → LED_Anode → LED_Cathode → GND
```
For the LED to light, current must enter the anode (Pin 2) and exit the cathode (Pin 1).

## Key Symbol Pin Definitions

### 2N7000 NMOS
- Pin 1 = S (Source)
- Pin 2 = G (Gate)
- Pin 3 = D (Drain)

### Generic LED (Device:LED)
- Pin 1 = K (Cathode) - connects to GND for current sink
- Pin 2 = A (Anode) - connects to current source

### Generic Resistor (Device:R)
- Pin 1 and Pin 2 are the two terminals
- No polarity (either direction works)

## Useful Resources

- SKiDL GitHub: https://github.com/xesscorp/skidl
- KiCad Library: https://kicad.org/
- KiCad Symbol Convention: Pin 1 is typically at the top-left
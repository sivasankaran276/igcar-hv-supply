# Analog High-Voltage DC–DC Power Supply

**Adjustable 500–1000 V DC Output | 5–24 V DC Input | Pure Analog Control**

![Status](https://img.shields.io/badge/Status-Under_Development-orange)
![Simulation](https://img.shields.io/badge/LTspice-6%2F6_PASS-brightgreen)
![Schematic](https://img.shields.io/badge/KiCad-10-blue)
![Control](https://img.shields.io/badge/Control-Pure_Analog-purple)
![Architecture](https://img.shields.io/badge/Topology-Isolated_Flyback-blue)

An analog-controlled, galvanically isolated high-voltage DC–DC converter designed to generate an adjustable 500–1000 V DC output from a variable 5–24 V DC input.

The design combines flyback conversion, a four-stage Cockcroft–Walton voltage multiplier, analog feedback regulation, and independent overvoltage protection.

> **Development Status:** Circuit architecture, LTspice simulation, and KiCad schematic development are in progress. Hardware implementation and experimental validation remain pending.

### Design Principles

- Pure-analog PWM control using the ADI LT3757A.
- Galvanically isolated flyback architecture.
- No microcontroller or firmware-based regulation.
- Independent primary-side and secondary-side overvoltage protection.
- Zero high-voltage breadboarding.
- PCB insulation and clearance designed with reference to IPC-2221B and IEC 61010-1, targeting at least 6.0 mm primary-to-secondary clearance.

**Provisional specifications:** The following parameters require engineering-guide approval before being treated as final:

- Output current target: 1 mA.
- Maximum output power target: 1 W at 1000 V.
- Intended detector load: GM tube, photomultiplier tube (PMT), or ionization chamber.
- Output ripple requirement.
- Final overvoltage protection (OVP) ceiling.

---

## 1. System Architecture

### 1.1 Functional Block Diagram

```mermaid
flowchart LR
    A["5–24 V DC Input"] --> B["Input Protection"]
    B --> C["LT3757A Analog PWM Controller"]
    C --> D["150 V N-MOSFET"]
    D --> E["EFD20 Flyback Transformer"]

    E --> F["150 Ω Surge Resistor"]
    F --> G["4-Stage Cockcroft–Walton Multiplier"]
    G --> H["Post-Filter"]
    H --> I["500–1000 V DC Output"]

    I --> J["HV Feedback Divider"]
    J --> K["OP07 Type-II PI Controller"]
    K --> C

    I --> L["Secondary OVP"]
    L --> M["LM339 Comparator"]
    M --> N["PC817 Optocoupler"]
    N --> C

    E --> O["Auxiliary Winding"]
    O --> P["Independent Primary OVP"]
    P --> C
```

### 1.2 Key Design Parameters

| Subsystem | Component / Configuration | Design Parameters |
|---|---|---|
| PWM Controller | ADI LT3757A | 100 kHz, Discontinuous Conduction Mode (DCM) |
| Timing Network | R_T | 100 kΩ |
| Current Sensing | R_sense | 56 mΩ |
| Snubber Network | R_snub / C_snub | 2.2 kΩ / 4.7 nF |
| Power Switch | Logic-level N-MOSFET | 150 V rating |
| Transformer | EFD20, N87 ferrite | 3 windings, 10:100:8 turns |
| Primary Inductance | L_p | 33 µH |
| Surge Limiting | Series resistor | 150 Ω |
| Voltage Multiplier | 4-stage Cockcroft–Walton | 10 nF / 2 kV capacitors, UF4007 diodes |
| Output Filter | RC filter | 2.2 kΩ / 10 nF |
| Output Bleeder | Series resistors | 2 × 25 MΩ |
| HV Feedback Divider | High-voltage resistors | 4 × 25 MΩ = 100 MΩ |
| Feedback Compensation | RC network | 250.63 kΩ // 220 pF |
| Analog Controller | OP07 | Rail-clamped Type-II PI |
| PI Compensation | RC network | 100 kΩ + 100 nF |
| Isolation Resistor | R21 | 1 kΩ |
| Secondary OVP | LM339 comparator | Approximately 1080 V |
| Isolation Interface | PC817 | Secondary-to-primary fault signaling |
| Auxiliary Winding | Primary backup OVP | 8 turns |
| OVP Blanking | RC network | 1 kΩ / 2.2 nF |
| Voltage Clamp | Zener clamp | 6.8 V |
| Shutdown | LT3757A SHDN/UVLO | Shutdown threshold below 1.22 V |

### 1.3 Analog Feedback Regulation

The output voltage is monitored using a 100 MΩ high-voltage resistor divider.

The scaled feedback signal is processed by an OP07-based Type-II PI controller.

The controller generates an analog control signal for the LT3757A PWM stage to regulate the output voltage.

The feedback path includes:

- High-voltage sensing divider.
- RC compensation network.
- Rail-clamped OP07 controller.
- 1 kΩ isolation resistor (R21).

### 1.4 Independent Overvoltage Protection

Two independent protection mechanisms are incorporated.

**Secondary-Side OVP**

- LM339 comparator.
- Approximately 1080 V provisional trip threshold.
- PC817 optocoupler for galvanic isolation.
- Fault signaling to the primary-side shutdown circuit.

**Primary Auxiliary-Winding Backup OVP**

- Independent 8-turn auxiliary winding.
- 1 kΩ / 2.2 nF blanking network.
- 6.8 V voltage clamp.
- LT3757A SHDN/UVLO shutdown interface.
- Shutdown threshold below 1.22 V.

---

## 2. Automated LTspice 26 Validation

The converter design has been evaluated through automated LTspice 26 simulations.

**Current simulation status: 6/6 PASS**

The following results are from the verified `v4.cir` simulation.

### 2.1 Simulation Results

| Test | Output / Peak Voltage | Ripple | MOSFET VDS |
|---|---:|---:|---:|
| T1 | 976.83 V | 2.32% | 55.21 V |
| T2 | 992.25 V | 0.77% | 89.56 V |
| T3 | 491.54 V | 1.69% | 56.38 V |
| T4 | 493.16 V | 1.37% | 90.03 V |
| T5 | 992.21 V | 0.78% | 66.98 V |
| T6 | 1397.5 V peak | — | 67.07 V |

**T6 Protection Validation**

| Parameter | Result |
|---|---:|
| Simulated peak voltage | 1397.5 V |
| SHDN voltage | 0.86 V |
| MOSFET VDS | 67.07 V |
| Simulation status | PASS |

These are simulation results, not physical hardware measurements. T6 evaluates the overvoltage shutdown response.

### 2.2 Simulation Waveform Gallery

<details>
<summary><b>View LTspice Simulation Waveforms (T1–T6)</b></summary>

#### Test T1
![T1 Simulation](05_reports/plots/T1.png)

#### Test T2
![T2 Simulation](05_reports/plots/T2.png)

#### Test T3
![T3 Simulation](05_reports/plots/T3.png)

#### Test T4
![T4 Simulation](05_reports/plots/T4.png)

#### Test T5
![T5 Simulation](05_reports/plots/T5.png)

#### Test T6
![T6 Simulation](05_reports/plots/T6.png)

</details>

---

## 3. KiCad 10 Schematic and Automation

The circuit schematic is developed using KiCad 10.

### 3.1 Schematic Information

| Parameter | Details |
|---|---|
| EDA Software | KiCad 10 |
| Schematic File | `IGCAR_HV_Supply.kicad_sch` |
| Sheet Size | A3 |
| Schematic Organization | 4 functional zones |
| ERC Errors | 0 |
| ERC Warnings | 0 |

### 3.2 Schematic Location

```text
03_kicad/
└── IGCAR_HV_Supply/
    └── IGCAR_HV_Supply.kicad_sch
```

### 3.3 Design Verification Reports

The following generated reports are maintained in the repository:

| File | Description |
|---|---|
| `05_reports/fab/erc_report.txt` | KiCad Electrical Rules Check report |
| `05_reports/fab/bom.csv` | Bill of Materials |
| `04_scripts/build_kicad_release.bat` | Automated KiCad release-build script |

### 3.4 Automated Build

The Windows batch script:

```text
04_scripts/build_kicad_release.bat
```

is used to automate the KiCad release-generation workflow.

---

## 4. Repository Structure

```text
igcar-hv-supply/
│
├── 03_kicad/
│   └── IGCAR_HV_Supply/
│       └── IGCAR_HV_Supply.kicad_sch
│
├── 04_scripts/
│   └── build_kicad_release.bat
│
├── 05_reports/
│   ├── plots/
│   │   ├── T1.png
│   │   ├── T2.png
│   │   ├── T3.png
│   │   ├── T4.png
│   │   ├── T5.png
│   │   └── T6.png
│   │
│   └── fab/
│       ├── erc_report.txt
│       └── bom.csv
│
└── README.md
```

*Additional simulation and design files are maintained in their respective project directories.*

---

## 5. Windows CLI Quick Start

### Prerequisites

- Windows 10/11
- LTspice 26
- KiCad 10
- Git

### Clone the Repository

```powershell
git clone https://github.com/sivasankaran276/igcar-hv-supply.git
```

```powershell
cd igcar-hv-supply
```

### Run the KiCad Release Script

```powershell
.\04_scripts\build_kicad_release.bat
```

### Open the Schematic

```powershell
Start-Process ".\03_kicad\IGCAR_HV_Supply\IGCAR_HV_Supply.kicad_sch"
```

### View Simulation Reports

```powershell
explorer .\05_reports\plots
```

```powershell
explorer .\05_reports\fab
```

---

## 6. Development Milestones

| Milestone | Description | Status |
|---|---|---|
| M1 | Design review, component verification and guide approval | Pending |
| M2 | Finalized circuit design and simulation validation | In Progress |
| M3 | PCB layout, isolation review and design verification | Pending |
| M4 | PCB fabrication, assembly and hardware testing | Pending |

Milestone completion is subject to design verification and guide approval.

---

## 7. High-Voltage Safety Notice

**WARNING: HIGH VOLTAGE — POTENTIALLY LETHAL**

This project involves generating DC voltages up to 1000 V.

High-voltage circuits can retain dangerous electrical energy even after the input supply has been disconnected.

The following safety requirements apply:

1. Never perform high-voltage breadboarding.
2. Maintain the specified primary-to-secondary isolation clearance.
3. Use appropriately rated capacitors, diodes, resistors and connectors.
4. Provide suitable discharge paths for high-voltage capacitors.
5. Verify that the output is discharged before handling the circuit.
6. Use properly rated test equipment and probes.
7. Perform hardware testing only under qualified supervision.
8. Do not touch the PCB or output terminals while the circuit is energized.
9. Verify insulation, creepage and clearance requirements before fabrication.

The PCB design references IPC-2221B and IEC 61010-1, with a target primary-to-secondary clearance of at least 6.0 mm. Final insulation requirements must be verified against the applicable standard, working voltage, environment and construction.

**Simulation success does not establish hardware safety or operational reliability.**

---

## 8. Project Information

| Field | Details |
|---|---|
| Project | Analog High-Voltage DC–DC Power Supply |
| Input | 5–24 V DC |
| Adjustable Output | 500–1000 V DC |
| Converter Topology | Isolated Flyback + Cockcroft–Walton |
| Control Architecture | Pure Analog PWM |
| PWM Controller | ADI LT3757A |
| Simulation | LTspice 26 |
| Schematic Design | KiCad 10 |
| Repository | `sivasankaran276/igcar-hv-supply` |

**Repository:**  
https://github.com/sivasankaran276/igcar-hv-supply

---

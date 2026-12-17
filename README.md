# Analog High-Voltage (HV) DC-DC Power Supply
### 5–24 V DC Input → 500–1000 V DC Adjustable Output

<p align="center">
  <img src="https://img.shields.io/badge/Architecture-Pure%20Analog-blue?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Control-Closed%20Loop-success?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Simulation-LTspice%207%2F7%20PASS-brightgreen?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Schematic-0%20ERC%20Errors-success?style=for-the-badge" />
  <img src="https://img.shields.io/badge/PCB%20Floorplan-0%20DRC%20Violations-success?style=for-the-badge" />
</p>

---

## Table of Contents

- [1. Project Overview](#1-project-overview)
- [2. PCB Design Preview](#2-pcb-design-preview)
- [3. Engineering Verification Snapshot](#3-engineering-verification-snapshot)
- [4. System Architecture](#4-system-architecture)
- [5. Fixed and Provisional Specifications](#5-fixed-and-provisional-specifications)
- [6. Engineering Design Decisions](#6-engineering-design-decisions)
- [7. LTspice Simulation and Verification](#7-ltspice-simulation-and-verification)
- [8. Transformer Design and Magnetics](#8-transformer-design-and-magnetics)
- [9. KiCad Schematic Design](#9-kicad-schematic-design)
- [10. PCB Floorplan and High-Voltage Isolation](#10-pcb-floorplan-and-high-voltage-isolation)
- [11. Safety and High-Voltage Bring-Up Procedure](#11-safety-and-high-voltage-bring-up-procedure)
- [12. Repository Structure](#12-repository-structure)
- [13. Engineering Documentation](#13-engineering-documentation)
- [14. Reproduction and Verification](#14-reproduction-and-verification)
- [15. Current Engineering Status](#15-current-engineering-status)
- [16. Hardware Validation Roadmap](#16-hardware-validation-roadmap)
- [17. Safety and Engineering Disclaimer](#17-safety-and-engineering-disclaimer)

---

# 1. Project Overview

This repository documents the engineering design, analytical calculations, circuit simulation, transformer development, schematic design, PCB floorplanning, and safety preparation of a **pure-analog, closed-loop high-voltage DC–DC power supply**.

The converter accepts a variable low-voltage DC input and generates an adjustable high-voltage DC output without using a microcontroller or digital control architecture.

The design combines a deep Discontinuous Conduction Mode (DCM) flyback converter, a four-stage Cockcroft–Walton (CW) voltage multiplier, an isolated analog feedback loop, and independent primary-side overvoltage protection.

The engineering workflow covers:

- Analytical converter and transformer calculations.
- LTspice circuit simulation and verification.
- Custom EFD20 flyback transformer design.
- KiCad schematic development.
- High-voltage PCB isolation and floorplanning.
- Electrical rule and design rule verification.
- High-voltage safety and controlled bring-up preparation.

## Key Specifications

| Parameter | Specification |
|---|---|
| Input Voltage | 5–24 V DC |
| Output Voltage | 500–1000 V DC adjustable |
| Output Adjustment | 10-turn RV1 potentiometer |
| Adjustment Scale | 50 V/turn |
| Control Architecture | Pure analog PWM |
| Feedback | Closed-loop isolated feedback |
| Switching Controller | LT3757A |
| Switching Frequency | 100 kHz |
| Converter Topology | Deep-DCM Flyback |
| Voltage Multiplier | 4-stage Cockcroft–Walton |
| Isolation | ≥ 6.0 mm primary-to-secondary |
| PCB | 2-layer, 2 oz copper, ENIG |

## Project Guides

- **External Guide:** Ramesh Sanga Sir (IGCAR)
- **Academic Guide:** Hemakumar Sir (PTU)

---

# 2. PCB Design Preview

The PCB floorplan is developed in KiCad 10 with dedicated primary-to-secondary isolation, high-voltage separation, milled air-gap slots, and a linear four-stage Cockcroft–Walton multiplier arrangement.

<p align="center">
  <img src="05_reports/plots/pcb_floorplan_preview.png"
       alt="Analog High Voltage DC-DC Power Supply PCB Floorplan"
       width="90%">
</p>

<p align="center">
  <em>KiCad 10 — Two-layer, 2 oz ENIG high-voltage PCB floorplan.</em>
</p>

**PCB Design Highlights**

- 100 × 80 mm PCB floorplan.
- Two-layer, 2 oz copper construction.
- Primary-to-secondary isolation barrier.
- 3.0 mm milled air-gap slots.
- Dedicated HV-to-HV clearance.
- Four isolated M3 mounting holes.
- Custom EFD20 transformer footprint.
- High-voltage warning silkscreen.

**Current Design Boundary:** This is an unrouted PCB floorplan. Final copper routing and Gerber export are intentionally held pending M1 specification freeze.

---

# 3. Engineering Verification Snapshot

The project has progressed through analytical development, LTspice verification, schematic completion, PCB floorplanning, and safety documentation.

| Engineering Area | Verification Status |
|---|---|
| LTspice Simulation | 7/7 PASS |
| KiCad Schematic v1.2 | 0 ERC Errors / 0 Warnings |
| Schematic Components | 92 |
| PCB Floorplan | Completed |
| PCB DRC | 0 Violations |
| PCB Nets | 54 |
| Custom KiCad Footprints | Developed |
| Transformer Calculations | Documented |
| HV Bring-Up SOP | Ready |
| Hardware Fabrication | Pending |
| Physical Validation | Pending |

### Verification Scope

The verification results represent different stages of engineering development:

- **Simulation verification:** Seven LTspice test scenarios passed.
- **Schematic verification:** Zero electrical rule errors and warnings.
- **PCB verification:** Zero reported DRC violations in the unrouted floorplan.
- **Safety preparation:** Inspection, controlled bring-up, protection testing, and discharge procedures documented.

> **Design Status:** Simulation, schematic verification, and PCB floorplanning are complete. Final copper routing and Gerber export remain pending M1 specification freeze. Physical hardware validation has not yet been established.

---

# 4. System Architecture

The system uses a high-frequency flyback converter followed by a four-stage Cockcroft–Walton multiplier to achieve the required high-voltage output.

The output is regulated through an isolated analog feedback loop, while an independent auxiliary-winding protection circuit monitors primary-side conditions.

## 4.1 Converter Architecture

```text
              5–24 V DC INPUT
                     |
                     v
          +----------------------+
          | Input Protection    |
          | & Conditioning      |
          +----------------------+
                     |
                     v
          +----------------------+
          | LT3757A Controller  |
          | 100 kHz PWM         |
          | Deep-DCM Flyback    |
          +----------------------+
                     |
                     v
          +----------------------+
          | EFD20 Flyback       |
          | Transformer         |
          | 10:100:8            |
          +----------------------+
                     |
                     v
          +----------------------+
          | 4-Stage              |
          | Cockcroft-Walton     |
          | Multiplier           |
          +----------------------+
                     |
                     v
          +----------------------+
          | HV RC Post-Filter    |
          | 2-Stage              |
          +----------------------+
                     |
                     v
             500–1000 V DC
                 OUTPUT
                     |
                     v
          +----------------------+
          | Isolated Feedback   |
          | OP07 + PC817        |
          +----------------------+
                     |
                     v
          +----------------------+
          | Analog PWM Control  |
          +----------------------+

       INDEPENDENT PROTECTION

       Primary Auxiliary Winding
                     |
                     v
       VIN-Independent Peak-to-Peak
             Primary Aux OVP
                     |
                     v
                SHDN Protection
```

## 4.2 Main Functional Blocks

| Subsystem | Implementation |
|---|---|
| PWM Controller | LT3757A |
| Switching Stage | 100 kHz deep-DCM flyback |
| Transformer | TDK EFD20 N87 |
| Voltage Multiplication | Four-stage Cockcroft–Walton |
| Output Filtering | Two-stage HV RC filter |
| Error Amplifier | OP07 |
| Isolation Feedback | PC817 optocoupler |
| Output Reference | TL431 |
| Voltage Adjustment | 10-turn RV1 |
| Independent OVP | Primary auxiliary peak-to-peak detection |

---

# 5. Fixed and Provisional Specifications

The design distinguishes between confirmed architectural requirements and specifications awaiting the M1 specification freeze.

## 5.1 Fixed Specifications

| Parameter | Confirmed Requirement |
|---|---|
| Input | 5–24 V DC |
| Output | 500–1000 V DC adjustable |
| Regulation Architecture | Pure analog closed-loop |
| PWM Generation | Analog |
| Microcontroller | Not used |
| Primary-to-Secondary Isolation | ≥ 6.0 mm |
| Output Adjustment | 10-turn RV1, 50 V/turn |

## 5.2 Pending M1 Specification Freeze

The following five parameters remain provisional:

| Parameter | Provisional Definition |
|---|---|
| Detector Load | GM tube / PMT / Ionization chamber |
| Maximum Output Current | 1 mA / 1 W working baseline |
| Ripple Ceiling | Pending confirmation |
| Regulation Target | Pending confirmation |
| Final OVP Threshold | Pending confirmation |

**Important:** The 1 mA / 1 W operating point is a working baseline, not a finalized output rating. Simulation results must not be interpreted as confirmation of the final detector-load specification.

## 5.3 Pre-Routing Hardware Review

Two hardware decisions remain open before final copper routing.

1. **J2 HV Output Connector:** Confirm the appropriate connector between a 5.08 mm terminal block, SHV coaxial jack, or 7.62/10.16 mm HV terminal block.

2. **U5 Isolated DC-DC Upgrade:** Review the existing B0312S-1WR3 SIP-4 footprint against a wide-creepage SIP-7/SMD isolated DC-DC alternative, such as the TRACO TEA1-xxxxHI series.

Final copper routing and Gerber export remain intentionally held pending M1 specification freeze.

---

# 6. Engineering Design Decisions

The converter architecture combines magnetic energy transfer, voltage multiplication, analog regulation, independent protection, and PCB isolation planning.

| Design Area | Selected Approach | Design Function |
|---|---|---|
| Converter Topology | Flyback | Isolated energy conversion |
| Switching Mode | Deep DCM | Defined transformer energy-transfer operation |
| PWM Controller | LT3757A | Analog switching control |
| Transformer | TDK EFD20 N87 | Flyback energy transfer |
| Voltage Multiplication | Four-stage CW | High-voltage generation |
| Feedback Amplifier | OP07 | Analog feedback processing |
| Feedback Isolation | PC817 | Galvanic feedback isolation |
| Output Reference | TL431 | Analog reference and regulation |
| Protection | Primary auxiliary OVP | Independent overvoltage protection |
| PCB Isolation | Milled air-gap slots | Physical isolation enhancement |
| Control Architecture | Pure analog | Microcontroller-free operation |

## 6.1 Isolation and Safety Design Rules

The PCB design incorporates the following specified requirements:

| Isolation Parameter | Requirement |
|---|---:|
| Primary-to-Secondary Clearance/Creepage | ≥ 6.0 mm |
| HV-to-HV Clearance | ≥ 3.0 mm |
| Milled Air-Gap Slots | 3.0 mm |
| PCB Construction | 2-layer, 2 oz ENIG |

The isolation requirements are referenced against IPC-2221B and IEC 61010-1.

These layout provisions are design requirements and do not independently establish completed safety certification.

---

# 7. LTspice Simulation and Verification

The converter has undergone seven LTspice verification scenarios.

**Simulation File:**

`02_ltspice/IGCAR_HV_LT3757A_1000V_1mA_DCM_v5.cir`

**Simulation Version:** LTspice 26

**Verification Status: 7/7 PASS**

## 7.1 Control Loop and Protection Upgrades

The verified simulation incorporates improvements to the PC817 feedback summing node, OP07 compensation, HV output filtering, and primary auxiliary overvoltage protection.

### PC817 / Voltage-Control Summing Node

| Component / Parameter | Value |
|---|---:|
| Optocoupler LED Resistor | 15 kΩ |
| R_VC_PU | 47 kΩ |
| R_VC_DN | 15 kΩ |
| G_OP07 | 100 µS |
| R_OP_Z | 47 kΩ |
| C_OP_INT | 33 nF |
| C_OP_HF | 4.7 nF |

### HV Output Filtering

| Parameter | Value |
|---|---:|
| Filter Stages | 2 |
| Resistance | 2.2 kΩ |
| Capacitance | 22 nF |
| Attenuation at 100 kHz | -59.3 dB |

### Independent Primary Auxiliary OVP

| Parameter | Value |
|---|---:|
| C_AUX_AC | 22 nF |
| Upper Divider Resistor | 11 kΩ |
| Lower Divider Resistor | 10 kΩ |
| Protection Method | VIN-independent peak-to-peak detection |

## 7.2 Simulation Results

The following results are extracted from:

`05_reports/sim_summary.csv`

| Test | Operating Condition | Vout / Mean | Ripple / Peak | Vds Max | Primary Peak Current | Error | Result |
|---|---|---:|---:|---:|---:|---:|---|
| T1 | 5 V, 1000 V, Maximum Duty | 991.32 V | 37.11 mVpp | 57.14 V | 3.169 A | 0.87% | PASS |
| T2 | 24 V, 1000 V, Maximum Stress | 991.56 V | 94.83 mVpp | 90.57 V | 4.394 A | 0.84% | PASS |
| T3 | 5 V, 500 V, Minimum Output | 491.51 V | 6.62 mVpp | 57.23 V | 3.172 A | 1.70% | PASS |
| T4 | 24 V, 500 V, Minimum Duty | 491.97 V | 147.43 mVpp | 90.90 V | 4.403 A | 1.61% | PASS |
| T5 | 12 V, 1000 V, Minimum CTR | 992.39 V | 27.62 mVpp | 67.35 V | 3.688 A | 0.76% | PASS |
| T6 | 12 V, Optocoupler Open Fault | 1363.05 V Mean | 1370.9 V Peak | 67.39 V | — | — | PASS |
| T7 | 12 V, Load Step | 996.29 V | 178.09 mVpp | 67.16 V | — | — | PASS |

### Additional T6 Protection Result

- SHDN minimum voltage: 0.92 V.

### Additional T7 Transient Results

- Load transition: 0.2 ↔ 1.0 mA.
- Output droop: 10.10 V.
- Output overshoot: 10.24 V.

**Verification Note:** These results represent circuit simulation performance under the specified test conditions, not measured hardware performance.

## 7.3 Simulation Waveform Gallery

All seven simulation waveform images are maintained in `05_reports/plots/`.

<table>
<tr>
<td width="50%">
<strong>T1 – 5 V / 1000 V Maximum Duty</strong><br>
<img src="05_reports/plots/T1_5V_1000V_MaxDuty.png" width="100%">
</td>
<td width="50%">
<strong>T2 – 24 V / 1000 V Maximum Stress</strong><br>
<img src="05_reports/plots/T2_24V_1000V_MaxStress.png" width="100%">
</td>
</tr>
<tr>
<td width="50%">
<strong>T3 – 5 V / 500 V Minimum Output</strong><br>
<img src="05_reports/plots/T3_5V_500V_MinOut.png" width="100%">
</td>
<td width="50%">
<strong>T4 – 24 V / 500 V Minimum Duty</strong><br>
<img src="05_reports/plots/T4_24V_500V_MinDuty.png" width="100%">
</td>
</tr>
<tr>
<td width="50%">
<strong>T5 – 12 V / 1000 V Minimum CTR</strong><br>
<img src="05_reports/plots/T5_12V_1000V_MinCTR.png" width="100%">
</td>
<td width="50%">
<strong>T6 – Optocoupler Open Fault</strong><br>
<img src="05_reports/plots/T6_12V_Fault_OptoOpen.png" width="100%">
</td>
</tr>
<tr>
<td width="50%">
<strong>T7 – Load-Step Response</strong><br>
<img src="05_reports/plots/T7_12V_1000V_LoadStep.png" width="100%">
</td>
<td width="50%">
</td>
</tr>
</table>

---

# 8. Transformer Design and Magnetics

The flyback transformer is designed around a TDK EFD20 N87 ferrite core.

The transformer design calculations and winding specifications are maintained in:

- `01_calcs/hv_design_calcs.py`
- `01_calcs/EFD20_Transformer_Winding_Spec.md`

## 8.1 Core and Bobbin

| Parameter | Specification |
|---|---|
| Core Manufacturer | TDK |
| Core Type | EFD20 |
| Core Material | N87 |
| Bobbin | B66418B1010D001 |
| Bobbin Configuration | 10-pin horizontal |

## 8.2 Winding Specifications

| Parameter | Value |
|---|---:|
| Primary Turns | 10 |
| Secondary Turns | 100 |
| Auxiliary Turns | 8 |
| Turns Ratio | 10:100:8 |
| Primary Inductance (L_p) | 33.0 µH ±10% |
| Secondary Inductance (L_s) | 3.30 mH |
| Auxiliary Inductance (L_aux) | 21.1 µH |
| Leakage Inductance (L_lk) | ≤ 0.85 µH |
| A_L | 330 nH/T² |
| Center-Leg Air Gap | 0.089 mm |

## 8.3 Magnetic Operating Conditions

| Parameter | Value |
|---|---:|
| Switching Frequency | 100 kHz |
| Operating Mode | Deep DCM |
| Total Duty Ratio (D_tot) | 0.374–0.753 |
| Maximum Flux Density (B_max) | 190.1 mT |
| IC Current Limit Operating Point | 51.3% margin below 390 mT at 100°C |
| Window Fill Factor (K_u) | 14.3% |

## 8.4 Transformer Insulation Requirements

| Parameter | Specification |
|---|---|
| Insulation Margin | 3.0 mm margin tape |
| Insulation Material | 3-layer Kapton tape |
| Hi-Pot Test | ≥ 3.0 kVrms / 60 s |
| Hi-Pot Leakage | < 0.5 mA |
| Insulation Resistance | ≥ 100 MΩ at 1000 V DC |

The transformer winding and insulation requirements are documented separately for manufacturing and inspection reference.

---

# 9. KiCad Schematic Design

The electrical schematic is developed in KiCad 10.

**Schematic File:**

`03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_sch`

## 9.1 Schematic Verification

| Parameter | Result |
|---|---|
| Schematic Size | A2 |
| Design Zones | 6 |
| Total Components | 92 |
| LTspice Synchronization | 1:1 with v5.cir |
| ERC Errors | 0 |
| ERC Warnings | 0 |

ERC verification report:

`05_reports/fab/erc_report.txt`

## 9.2 Key Schematic Subcircuits

| Reference | Component / Function |
|---|---|
| U5 | B0312S-1WR3 isolated 12 V supply |
| U6 | MCP1792T-3302E/DB thermal-upgraded regulator |
| U7 | TL431 reference and regulation |
| RV1 | 10-turn output voltage adjustment |
| U8 | OP07 buffered 1000:1 voltage monitor |
| J3 | Buffered voltage monitoring output |
| LM339 | Three-LED system status indication |

## 9.3 Thermal Design – U6

The U6 regulator uses the MCP1792T-3302E/DB in an SOT-223-3_TabPin2 package.

The PCB reserves:

- Approximately 410 mm² thermal area.
- 2 oz GND thermal copper.
- At least 250 mm² required thermal pour.
- Approximately 1.3 W thermal design condition at 24 V.

## 9.4 OVP and Status Indication

The schematic incorporates:

- 2.70 V OVP divider.
- TL431-based analog reference.
- OP07 buffered 1000:1 HV monitor.
- LM339-based three-LED status indication.

| LED | Indication |
|---|---|
| Amber | HV > 50 V |
| Green | HV Ready |
| Red | OVP Trip |

---

# 10. PCB Floorplan and High-Voltage Isolation

The PCB floorplan is developed in KiCad as a two-layer board with high-voltage isolation and mechanical separation incorporated into the layout.

**PCB Files:**

- `03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_pcb`
- `03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_dru`

## 10.1 PCB Specifications

| Parameter | Specification |
|---|---|
| Board Dimensions | 100 × 80 mm |
| Board Layers | 2 |
| Copper Weight | 2 oz |
| Surface Finish | ENIG |
| Board Shape | Rounded |
| Mounting Holes | 4 × isolated M3 NPTH |
| Isolation Slots | 3.0 mm milled air-gap slots |
| Primary-to-Secondary Isolation | ≥ 6.0 mm |
| HV-to-HV Clearance | ≥ 3.0 mm |

## 10.2 Isolation and Layout Features

The PCB floorplan incorporates:

1. Dedicated primary-to-secondary isolation barrier.
2. 6.0 mm F.Cu/B.Cu keepout zone.
3. Custom isolation rules through `ISO_BARRIER_KEEPOUT`.
4. 3.0 mm milled air-gap slots on Edge.Cuts.
5. Linear four-stage Cockcroft–Walton multiplier.
6. 3.55 mm pad-to-pad clearance in the CW multiplier.
7. Linear high-voltage feedback string.
8. Four isolated M3 mounting holes.
9. High-voltage warning silkscreen.

**PCB Safety Warning:**

`CAUTION: 1000 V DC — NO LIVE PROBING`

## 10.3 Custom KiCad Library

Custom footprints are maintained in:

`03_kicad/IGCAR_HV_Supply/igcar_hv.pretty/`

### EFD20 Transformer Footprint

- Custom 10-pin horizontal footprint.
- 3.75 mm pin pitch.
- 17.5 mm primary-to-secondary row spacing.
- Pin 6 = SEC−.
- Pin 10 = SEC+.
- 15.0 mm HV pin creepage.

### Mornsun Isolated DC-DC Footprint

- B0312S-1WR3 SIP-4 footprint.

## 10.4 PCB Design Rule Verification

The PCB floorplan has undergone DRC verification.

| Verification Parameter | Result |
|---|---|
| Components | 92 |
| Nets | 54 |
| Clearance Violations | 0 |
| Creepage Violations | 0 |
| Courtyard Violations | 0 |
| Keepout Violations | 0 |
| Parity Violations | 0 |
| Expected Pre-Routing Unconnected Items | 171 |

Custom `.kicad_dru` rules have also been verified using a negative self-test.

**Important:** The 171 unconnected items are expected in the intentionally unrouted floorplan. Zero DRC violations do not indicate a completed routed PCB.

---

# 11. Safety and High-Voltage Bring-Up Procedure

High-voltage testing requires controlled laboratory procedures, suitable isolation, and verified discharge conditions.

The project includes a dedicated bring-up and safety document:

`05_reports/HV_Bringup_and_Safety_SOP.md`

## 11.1 Pre-Power Inspection

The SOP includes:

- IPA flux audit.
- Transformer LCR verification.
- Transformer turns-ratio verification.
- 3.0 kVrms Hi-Pot inspection.
- PCB isolation inspection.

## 11.2 Three-Stage Bring-Up

The prescribed bring-up process is divided into three stages.

| Stage | Description |
|---|---|
| Stage 1 | Primary housekeeping |
| Stage 2 | Secondary analog control |
| Stage 3 | Current-limited HV ramp |

## 11.3 Protection Verification

The procedure includes a controlled auxiliary OVP fault test to verify the independent primary-side protection architecture.

## 11.4 Output Discharge Requirements

For the 27 nF v1.2 output capacitance, the SOP documents the open-circuit bleed-down calculations.

| Parameter | Value |
|---|---:|
| Output Capacitance | 27 nF |
| Time Constant | 0.90 s |
| Discharge Time to <50 V | 2.70 s |
| Mandatory Waiting Period | ≥ 15 s |
| Final Probe Verification | < 5 V |
| Discharge Wand | 1 MΩ / 5 W |

The procedure also includes a 25-line printable M3 laboratory sign-off log covering P-01 to F-03.

**Safety Notice:** Never perform live probing of the high-voltage section. Follow the complete bring-up SOP, verify the output voltage with an appropriately rated HV probe, and use the specified discharge procedure before handling the circuit.

---

# 12. Repository Structure

The repository is organized into engineering calculations, simulation, PCB design, automation scripts, and verification reports.

```text
igcar-hv-supply/
│
├── 01_calcs/
│   ├── hv_design_calcs.py
│   └── EFD20_Transformer_Winding_Spec.md
│
├── 02_ltspice/
│   └── IGCAR_HV_LT3757A_1000V_1mA_DCM_v5.cir
│
├── 03_kicad/
│   └── IGCAR_HV_Supply/
│       ├── IGCAR_HV_Supply.kicad_sch
│       ├── IGCAR_HV_Supply.kicad_pcb
│       ├── IGCAR_HV_Supply.kicad_pro
│       ├── IGCAR_HV_Supply.kicad_dru
│       └── igcar_hv.pretty/
│
├── 04_scripts/
│   ├── run_igcar_sim_suite.py
│   └── build_kicad_release.bat
│
└── 05_reports/
    ├── IGCAR_HV_Supply_Spec_Freeze_Sheet_M1_v2.pdf
    ├── HV_Bringup_and_Safety_SOP.md
    ├── sim_summary.csv
    │
    ├── plots/
    │   ├── T1_5V_1000V_MaxDuty.png
    │   ├── T2_24V_1000V_MaxStress.png
    │   ├── T3_5V_500V_MinOut.png
    │   ├── T4_24V_500V_MinDuty.png
    │   ├── T5_12V_1000V_MinCTR.png
    │   ├── T6_12V_Fault_OptoOpen.png
    │   ├── T7_12V_1000V_LoadStep.png
    │   └── pcb_floorplan_preview.png
    │
    └── fab/
        ├── bom_sourced.csv
        ├── erc_report.txt
        └── drc_report.txt
```

---

# 13. Engineering Documentation

The following documents provide additional technical details and verification evidence.

| Document | Description |
|---|---|
| [M1 Specification Freeze Sheet](05_reports/IGCAR_HV_Supply_Spec_Freeze_Sheet_M1_v2.pdf) | Project specification and pending design decisions |
| [HV Bring-Up and Safety SOP](05_reports/HV_Bringup_and_Safety_SOP.md) | Inspection, testing, protection, and discharge procedure |
| [Transformer Winding Specification](01_calcs/EFD20_Transformer_Winding_Spec.md) | EFD20 transformer construction and insulation requirements |
| [Sourced BOM](05_reports/fab/bom_sourced.csv) | 55 grouped MPN lines across all 92 components |
| [ERC Verification Report](05_reports/fab/erc_report.txt) | KiCad schematic electrical rule verification |
| [DRC Verification Report](05_reports/fab/drc_report.txt) | KiCad PCB design rule verification |

---

# 14. Reproduction and Verification

The repository includes Python scripts and native engineering files to reproduce the analytical calculations, simulation suite, and KiCad verification.

## 14.1 Transformer Design Calculations

```bash
python 01_calcs/hv_design_calcs.py
```

## 14.2 LTspice Simulation Suite

```bash
python 04_scripts/run_igcar_sim_suite.py
```

## 14.3 KiCad Schematic ERC

```bash
kicad-cli sch erc --exit-code-violations 03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_sch
```

## 14.4 KiCad PCB DRC

```bash
kicad-cli pcb drc 03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_pcb
```

## Required Software

- Python
- LTspice 26
- KiCad 10
- KiCad CLI

---

# 15. Current Engineering Status

The design has progressed through analytical development, simulation verification, schematic completion, PCB floorplanning, and safety documentation.

| Engineering Area | Current Status |
|---|---|
| Analytical Design | Completed |
| Transformer Calculations | Documented |
| LTspice Simulation | 7/7 PASS |
| KiCad Schematic v1.2 | 0 ERC Errors |
| Schematic Components | 92 |
| PCB Floorplan | Completed |
| PCB DRC | 0 Violations |
| HV Bring-Up SOP | Ready |
| M1 Specification Freeze | Pending |
| Final Copper Routing | Intentionally Held |
| Gerber Export | Intentionally Held |
| Hardware Fabrication | Pending |
| Physical Validation | Pending |

## Remaining Engineering Activities

1. Complete M1 specification freeze.
2. Confirm detector load and maximum output current.
3. Finalize ripple, regulation, and OVP requirements.
4. Resolve J2 connector selection.
5. Review the U5 isolation component upgrade.
6. Proceed with final copper routing after specification confirmation.
7. Complete Gerber generation and subsequent hardware validation.

**Current Design Boundary:** The present verification status establishes analytical, simulated, schematic, and unrouted PCB-floorplan readiness. It does not establish fabricated hardware, physical high-voltage operation, or experimentally validated performance.

---

# 16. Hardware Validation Roadmap

The next engineering stage will focus on physical implementation and laboratory validation after specification freeze and PCB release.

### Planned Activities

| Stage | Activity | Status |
|---|---|---|
| 1 | Complete M1 specification freeze | Pending |
| 2 | Resolve remaining hardware selections | Pending |
| 3 | Complete PCB copper routing | Pending |
| 4 | Generate manufacturing Gerber files | Pending |
| 5 | Fabricate and inspect the PCB | Pending |
| 6 | Verify transformer electrical and insulation parameters | Pending |
| 7 | Perform staged power-up according to the safety SOP | Pending |
| 8 | Validate output regulation, ripple, and protection experimentally | Pending |

These are planned activities, not completed hardware tests.

Physical validation results will be documented separately when the corresponding laboratory tests have been performed.

---

# 17. Safety and Engineering Disclaimer

This project involves potentially lethal high-voltage DC circuitry.

The 500–1000 V output requires appropriate insulation, isolation, current limiting, controlled testing, and verified discharge procedures.

- Never breadboard the high-voltage stage.
- Never probe energized high-voltage circuitry.
- Maintain the specified primary-to-secondary isolation.
- Follow the documented transformer insulation requirements.
- Perform controlled bring-up according to the safety SOP.
- Verify discharge before handling the circuit.

The simulation and PCB verification results are engineering design evidence and must not be treated as substitutes for physical testing, electrical safety certification, or laboratory validation.

---

<p align="center">
  <strong>Analog High-Voltage DC–DC Power Supply</strong>
  <br>
  Pure Analog Control • Isolated Feedback • Deep-DCM Flyback • High-Voltage Safety
  <br><br>
  <em>Engineering Design • Circuit Simulation • Magnetics • PCB Isolation • Safety Verification</em>
</p>

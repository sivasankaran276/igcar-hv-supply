# Analog High-Voltage (HV) DC-DC Power Supply
### 5–24 V DC Input → 500–1000 V DC Adjustable Output

<p align="center">
  <img src="https://img.shields.io/badge/Architecture-Pure%20Analog-blue?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Control-Closed%20Loop-success?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Simulation-LTspice%207%2F7%20PASS-brightgreen?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Schematic-0%20ERC%20Errors-success?style=for-the-badge" />
  <img src="https://img.shields.io/badge/PCB%20Routed-0%20DRC%20%7C%200%20Unconnected-success?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Gerber%20Release-v1.0%20Ready-brightgreen?style=for-the-badge" />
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
- [10. PCB Layout, Routing, and High-Voltage Isolation](#10-pcb-layout-routing-and-high-voltage-isolation)
- [11. Safety and High-Voltage Bring-Up Procedure](#11-safety-and-high-voltage-bring-up-procedure)
- [12. Repository Structure](#12-repository-structure)
- [13. Engineering Documentation](#13-engineering-documentation)
- [14. Reproduction and Verification](#14-reproduction-and-verification)
- [15. Current Engineering Status](#15-current-engineering-status)
- [16. Hardware Validation Roadmap](#16-hardware-validation-roadmap)
- [17. Safety and Engineering Disclaimer](#17-safety-and-engineering-disclaimer)

---

# 1. Project Overview

This repository documents the engineering design, analytical calculations, circuit simulation, transformer development, schematic design, 2-layer high-voltage PCB routing, manufacturing Gerber/assembly release, and safety preparation of a **pure-analog, closed-loop high-voltage DC–DC power supply**.

The converter accepts a variable low-voltage DC input and generates an adjustable high-voltage DC output without using a microcontroller or digital control architecture.

The design combines a deep Discontinuous Conduction Mode (DCM) flyback converter, a four-stage Cockcroft–Walton (CW) voltage multiplier, an isolated analog feedback loop, and independent primary-side overvoltage protection.

The engineering workflow covers:

- Analytical converter and transformer calculations.
- LTspice circuit simulation and verification.
- Custom EFD20 flyback transformer design.
- KiCad schematic development.
- High-voltage 2-layer PCB routing, copper pours, and isolation barrier enforcement.
- Electrical rule and design rule verification (0 ERC / 0 DRC / 0 unconnected pads).
- Manufacturing and assembly release packaging (Gerbers, Excellon drills, CPL, PDFs, STEP, 3D renders).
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

The 2-layer high-voltage PCB is fully routed in KiCad 10 with dedicated primary-to-secondary galvanic isolation, high-voltage separation, 3.0 mm unplated milled air-gap slots, stitched thermal copper pours, and a linear four-stage Cockcroft–Walton multiplier arrangement. **M2 Full PCB Routing & Manufacturing Gerber Release (v1.0) is complete.**

<p align="center">
  <img src="05_reports/plots/pcb_3d_top.png"
       alt="Analog High Voltage DC-DC Power Supply 3D Top Render"
       width="90%">
</p>

<p align="center">
  <em>KiCad 10 — High-resolution 3D top render of the routed 2-layer, 2 oz ENIG high-voltage PCB (100 × 80 mm).</em>
</p>

<table>
<tr>
<td width="50%">
<strong>Routed Top Layer (F.Cu + Silkscreen + Isolation Barrier)</strong><br>
<img src="05_reports/plots/pcb_routed_front.png" alt="Routed PCB Front Copper Layer" width="100%">
</td>
<td width="50%">
<strong>Routed Bottom Layer (B.Cu Split GND / GND_ISO Pours)</strong><br>
<img src="05_reports/plots/pcb_routed_back.png" alt="Routed PCB Back Copper Layer" width="100%">
</td>
</tr>
</table>

**PCB Design & Manufacturing Release Highlights**

- 100 × 80 mm rounded PCB, 1.60 mm High-Tg FR4 (Tg ≥ 150 °C, CTI ≥ 400 V / PLC 2 preferred).
- Two-layer, 2 oz (70 µm) finished copper outer layers with ENIG surface finish.
- ≥ 6.0 mm primary-to-secondary galvanic isolation barrier with 3.0 mm unplated milled air-gap slots on `Edge.Cuts`.
- Dedicated ≥ 3.0 mm HV-to-HV clearance across the 4-stage CW multiplier and HV post-filter.
- Stitched ~410 mm² 2 oz GND thermal copper pour under U6 (SOT-223 linear regulator).
- Four isolated 3.2 mm M3 NPTH mounting holes and high-voltage warning silkscreen on both sides.
- Custom EFD20 horizontal transformer footprint and 0 DRC violations / 0 unconnected pads.
- Complete fab & assembly release: [Gerber + Drill ZIP (v1.0)](05_reports/fab/IGCAR_HV_Supply_Gerbers_v1.0.zip), [Fabrication Notes](05_reports/fab/FAB_NOTES.txt), [Pick-and-Place CPL](05_reports/fab/IGCAR_HV_Supply_CPL.csv), [Schematic PDF](05_reports/fab/IGCAR_HV_Supply_Schematic.pdf), [PCB Assembly PDF](05_reports/fab/IGCAR_HV_Supply_PCB_Assembly.pdf), and [3D STEP Model](05_reports/fab/IGCAR_HV_Supply_3D.step).

**Current Design Boundary:** M2 full 2-layer copper routing, DRC verification (0 violations, 0 unconnected pads), and manufacturing/assembly release packaging are complete. Physical PCB fabrication and laboratory hardware validation remain pending.

---

# 3. Engineering Verification Snapshot

The project has completed analytical development, LTspice verification, KiCad schematic design, full 2-layer PCB routing, manufacturing Gerber/assembly release packaging, and safety documentation.

| Engineering Area | Verification Status |
|---|---|
| LTspice Simulation | 7/7 PASS |
| KiCad Schematic v1.2 | 0 ERC Errors / 0 Warnings |
| Schematic Components | 92 |
| M2 Full PCB Routing | Completed (2-layer, 2 oz Cu, thermal pours) |
| PCB DRC | 0 Violations / 0 Unconnected Pads |
| PCB Nets | 54 |
| Manufacturing Gerber Release | v1.0 Complete (Gerbers ZIP, Drills, FAB Notes) |
| Assembly & CAD Deliverables | Complete (CPL CSV, Schematic/Assembly PDFs, STEP, 3D Renders) |
| Custom KiCad Footprints | Developed |
| Transformer Calculations | Documented |
| HV Bring-Up SOP | Ready |
| Hardware Fabrication | Ready for Fab Release |
| Physical Validation | Pending |

### Verification Scope

The verification results represent completed design and manufacturing-release milestones:

- **Simulation verification:** Seven LTspice test scenarios passed.
- **Schematic verification:** Zero electrical rule errors and warnings.
- **PCB verification:** Fully routed 2-layer board with zero DRC violations, zero unconnected pads, and zero footprint errors.
- **Manufacturing release:** Verified 9-layer Gerber set, separated PTH/NPTH Excellon drill files + PDF drill maps, fabrication notes, pick-and-place CPL CSV, Schematic/Assembly PDFs, and 3D STEP/PNG models.
- **Safety preparation:** Inspection, controlled bring-up, protection testing, and discharge procedures documented.

> **Design Status:** M2 Full PCB Routing and Manufacturing Gerber Release (v1.0) are complete. Physical PCB fabrication and laboratory hardware validation have not yet been performed.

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

## 5.3 Hardware Implementation Baseline (Release v1.0)

The M2 routed PCB and v1.0 Gerber release implement the working prototype hardware baseline while keeping two optional revision items tracked for post-freeze review:

1. **J2 HV Output Connector:** Implemented as a 5.08 mm 2-pin HV terminal block in Release v1.0; optional SHV coaxial jack or 7.62/10.16 mm HV terminal block remains noted for final enclosure integration.

2. **U5 Isolated DC-DC Module:** Implemented with the B0312S-1WR3 SIP-4 footprint in Release v1.0; optional wide-creepage SIP-7/SMD isolated DC-DC upgrade (such as TRACO TEA1-xxxxHI) remains documented for future revision if required by final M1 sign-off.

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

# 10. PCB Layout, Routing, and High-Voltage Isolation

The PCB is fully routed in KiCad 10 as a two-layer, 2 oz copper board with enforced high-voltage galvanic isolation, split primary/secondary ground pours, stitched thermal dissipation copper, and complete manufacturing release files.

**PCB Files:**

- `03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_pcb`
- `03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_dru`

## 10.1 PCB Specifications

| Parameter | Specification |
|---|---|
| Board Dimensions | 100 × 80 mm (rounded corners) |
| Board Layers | 2 (F.Cu, B.Cu) |
| Board Thickness & Laminate | 1.60 mm FR4, Tg ≥ 150 °C, CTI ≥ 400 V (PLC 2 preferred) |
| Copper Weight | 2 oz (70 µm) finished copper outer layers |
| Surface Finish | ENIG (RoHS / lead-free) |
| Soldermask / Silkscreen | Green LPI / White legend (both sides) |
| Mounting Holes | 4 × 3.2 mm isolated M3 NPTH |
| Isolation Slots | 3.0 mm unplated milled air-gap slots on `Edge.Cuts` |
| Primary-to-Secondary Isolation | ≥ 6.0 mm |
| HV-to-HV Clearance | ≥ 3.0 mm |
| Electrical Test | 100% flying-probe continuity & isolation E-test |

## 10.2 Isolation and Layout Features

The routed PCB incorporates:

1. Dedicated ≥ 6.0 mm primary-to-secondary galvanic isolation barrier.
2. 6.0 mm `F.Cu`/`B.Cu` copper keepout zone with zero copper bridging.
3. Custom HV isolation rules enforced via `ISO_BARRIER_KEEPOUT` in `.kicad_dru`.
4. 3.0 mm unplated milled air-gap slots on `Edge.Cuts` beneath `T1`, `U2`, and below `U5`.
5. Split `B.Cu` ground pours (`GND` primary and `GND_ISO` secondary) with zero copper beneath the HV multiplier.
6. Stitched ~410 mm² 2 oz thermal `GND` pour on `F.Cu`/`B.Cu` under `U6`.
7. Linear four-stage Cockcroft–Walton multiplier with 3.55 mm pad-to-pad HV clearance.
8. Linear high-voltage feedback resistor string (`R12`–`R17`).
9. Four isolated 3.2 mm M3 NPTH mounting holes and dual-sided high-voltage warning silkscreen.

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

The fully routed PCB passes KiCad 10 DRC with zero errors and zero unconnected nets.

| Verification Parameter | Result |
|---|---|
| Components | 92 |
| Nets | 54 |
| Plated Holes (PTH) | 233 (0.30–1.30 mm) |
| Unplated Holes (NPTH) | 4 (3.20 mm M3 mounting) |
| Clearance Violations | 0 |
| Creepage Violations | 0 |
| Courtyard Violations | 0 |
| Keepout Violations | 0 |
| Parity / Footprint Errors | 0 |
| Unconnected Pads | 0 |

Custom `.kicad_dru` HV isolation rules have also been verified using a negative self-test.

## 10.5 Manufacturing & Assembly Release Package (v1.0)

All fabrication and assembly deliverables are generated directly from KiCad 10 CLI and stored in `05_reports/fab/`:

- **Fab Gerber & Drill Archive:** [IGCAR_HV_Supply_Gerbers_v1.0.zip](05_reports/fab/IGCAR_HV_Supply_Gerbers_v1.0.zip) (`F.Cu`, `B.Cu`, `F.Mask`, `B.Mask`, `F.SilkS`, `B.SilkS`, `F.Paste`, `B.Paste`, `Edge.Cuts`, `PTH.drl`, `NPTH.drl`, PDF drill maps, drill report, `.gbrjob`)
- **PCB House Fabrication Notes:** [FAB_NOTES.txt](05_reports/fab/FAB_NOTES.txt)
- **Pick-and-Place Centroid (CPL):** [IGCAR_HV_Supply_CPL.csv](05_reports/fab/IGCAR_HV_Supply_CPL.csv) (both sides, metric mm)
- **Schematic Drawing (PDF):** [IGCAR_HV_Supply_Schematic.pdf](05_reports/fab/IGCAR_HV_Supply_Schematic.pdf)
- **PCB Assembly Drawing (PDF):** [IGCAR_HV_Supply_PCB_Assembly.pdf](05_reports/fab/IGCAR_HV_Supply_PCB_Assembly.pdf) (`F.Fab` + `F.SilkS` + `Edge.Cuts`, 1:1 scale)
- **3D Mechanical CAD Model:** [IGCAR_HV_Supply_3D.step](05_reports/fab/IGCAR_HV_Supply_3D.step)
- **3D Visual Renders:** [Top View](05_reports/plots/pcb_3d_top.png) | [Bottom View](05_reports/plots/pcb_3d_bottom.png)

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
    │   ├── pcb_floorplan_preview.png
    │   ├── pcb_routed_front.png
    │   ├── pcb_routed_back.png
    │   ├── pcb_3d_top.png
    │   └── pcb_3d_bottom.png
    │
    └── fab/
        ├── gerbers/
        ├── IGCAR_HV_Supply_Gerbers_v1.0.zip
        ├── FAB_NOTES.txt
        ├── IGCAR_HV_Supply_CPL.csv
        ├── IGCAR_HV_Supply_Schematic.pdf
        ├── IGCAR_HV_Supply_PCB_Assembly.pdf
        ├── IGCAR_HV_Supply_3D.step
        ├── bom.csv
        ├── bom_sourced.csv
        ├── erc_report.txt
        ├── drc_report.txt
        └── drc_report.json
```

---

# 13. Engineering Documentation

The following documents and release packages provide technical details, verification evidence, and manufacturing files.

| Document / Release File | Description |
|---|---|
| [Gerber & Drill Release ZIP (v1.0)](05_reports/fab/IGCAR_HV_Supply_Gerbers_v1.0.zip) | Full 9-layer Gerbers, PTH/NPTH Excellon drills, and drill maps |
| [PCB Fabrication Notes](05_reports/fab/FAB_NOTES.txt) | PCB house stackup, 2 oz ENIG, High-Tg/CTI FR4, milled slots, and E-test spec |
| [Pick-and-Place CPL CSV](05_reports/fab/IGCAR_HV_Supply_CPL.csv) | Component centroid coordinates (both sides, mm) |
| [Schematic PDF](05_reports/fab/IGCAR_HV_Supply_Schematic.pdf) | Full A2 electrical schematic drawing |
| [PCB Assembly Drawing PDF](05_reports/fab/IGCAR_HV_Supply_PCB_Assembly.pdf) | 1:1 top assembly drawing (`F.Fab` + `F.SilkS` + `Edge.Cuts`) |
| [3D Mechanical STEP Model](05_reports/fab/IGCAR_HV_Supply_3D.step) | Board + 3D component CAD assembly for enclosure fit checks |
| [M1 Specification Freeze Sheet](05_reports/IGCAR_HV_Supply_Spec_Freeze_Sheet_M1_v2.pdf) | Project specification and review parameters |
| [HV Bring-Up and Safety SOP](05_reports/HV_Bringup_and_Safety_SOP.md) | Inspection, testing, protection, and discharge procedure |
| [Transformer Winding Specification](01_calcs/EFD20_Transformer_Winding_Spec.md) | EFD20 transformer construction and insulation requirements |
| [Sourced BOM](05_reports/fab/bom_sourced.csv) | 55 grouped MPN lines across all 92 components |
| [ERC Verification Report](05_reports/fab/erc_report.txt) | KiCad schematic electrical rule verification (0 errors / 0 warnings) |
| [DRC Verification Report](05_reports/fab/drc_report.txt) | KiCad PCB design rule verification (0 violations / 0 unconnected) |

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

## 14.5 One-Click Manufacturing & Assembly Release Build

Reproduces ERC, DRC, BOM, Gerbers, Excellon drills + maps, Gerber ZIP, CPL CSV, Schematic/Assembly PDFs, 3D STEP model, and 3D PNG renders in a single command:

```bat
04_scripts\build_kicad_release.bat
```

## Required Software

- Python
- LTspice 26
- KiCad 10
- KiCad CLI

---

# 15. Current Engineering Status

The design has completed analytical development, LTspice simulation verification, KiCad schematic capture, M2 full 2-layer PCB routing, manufacturing Gerber/assembly release packaging, and safety documentation.

| Engineering Area | Current Status |
|---|---|
| Analytical Design | Completed |
| Transformer Calculations | Documented |
| LTspice Simulation | 7/7 PASS |
| KiCad Schematic v1.2 | 0 ERC Errors / 0 Warnings |
| Schematic Components | 92 |
| M2 Full PCB Routing | Completed (2-layer, 2 oz Cu, thermal pours) |
| PCB DRC | 0 Violations / 0 Unconnected Pads |
| Manufacturing & Gerber Release (v1.0) | Completed (Gerbers ZIP, Drills, FAB Notes, CPL, PDFs, STEP, 3D Renders) |
| HV Bring-Up SOP | Ready |
| Hardware Fabrication | Ready for PCB Fab |
| Physical Validation | Pending |

## Remaining Engineering Activities

1. Confirm final M1 detector-load sign-off parameters before production batch ordering.
2. Fabricate bare PCBs using `IGCAR_HV_Supply_Gerbers_v1.0.zip` and `FAB_NOTES.txt`.
3. Wind and Hi-Pot verify the EFD20 flyback transformer (≥ 3.0 kVrms / 60 s).
4. Assemble PCB using `bom_sourced.csv`, `IGCAR_HV_Supply_CPL.csv`, and `IGCAR_HV_Supply_PCB_Assembly.pdf`.
5. Execute staged power-up and laboratory validation per `HV_Bringup_and_Safety_SOP.md`.

**Current Design Boundary:** The present verification status establishes analytical, simulated, schematic, fully routed PCB, and manufacturing release package readiness. It does not establish fabricated hardware, physical high-voltage operation, or experimentally validated performance.

---

# 16. Hardware Validation Roadmap

With M2 PCB routing and v1.0 Gerber release complete, the next engineering stage focuses on physical fabrication, transformer qualification, assembly, and laboratory validation.

### Planned Activities

| Stage | Activity | Status |
|---|---|---|
| 1 | Analytical design, LTspice 7/7 verification, and KiCad schematic | Completed |
| 2 | M2 full 2-layer HV PCB copper routing and 0-error DRC | Completed |
| 3 | Manufacturing Gerber, drill, CPL, PDF, STEP, and 3D release package | Completed |
| 4 | Final M1 specification sign-off and PCB fabrication order | Pending |
| 5 | Fabricate and inspect the bare PCB (milled slots, 2 oz ENIG, E-test) | Pending |
| 6 | Wind and verify transformer electrical and 3.0 kVrms Hi-Pot insulation parameters | Pending |
| 7 | Perform staged power-up according to the safety SOP | Pending |
| 8 | Validate output regulation, ripple, and OVP protection experimentally | Pending |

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

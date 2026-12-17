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

## 1. Project Overview

This repository documents the design, simulation, transformer engineering, schematic development, PCB floorplanning, and safety preparation of a **pure-analog, closed-loop high-voltage DC–DC power supply**.

The converter accepts a variable low-voltage DC input and generates an adjustable high-voltage DC output without using a microcontroller or digital control architecture.

The design combines a deep Discontinuous Conduction Mode (DCM) flyback converter, a four-stage Cockcroft–Walton (CW) voltage multiplier, isolated analog feedback, and independent primary-side overvoltage protection.

The engineering workflow covers analytical calculations, LTspice verification, transformer design, KiCad schematic development, PCB isolation planning, and controlled high-voltage bring-up preparation.

### Key Specifications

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

### Project Guides

- **External Guide:** Ramesh Sanga Sir (IGCAR)
- **Academic Guide:** Hemakumar Sir (PTU)

---

## 2. System Architecture

The system uses a high-frequency flyback converter followed by a four-stage Cockcroft–Walton multiplier to achieve the required high-voltage output.

The output is regulated through an isolated analog feedback loop, while an independent auxiliary-winding protection circuit monitors primary-side conditions.

### Converter Architecture

```text
             5–24 V DC INPUT
                    |
                    v
          +-------------------+
          | Input Protection |
          | & Conditioning   |
          +-------------------+
                    |
                    v
          +-------------------+
          | LT3757A Controller|
          | 100 kHz PWM       |
          | Deep-DCM Flyback  |
          +-------------------+
                    |
                    v
          +-------------------+
          | EFD20 Flyback     |
          | Transformer       |
          | 10:100:8          |
          +-------------------+
                    |
                    v
          +-------------------+
          | 4-Stage           |
          | Cockcroft-Walton  |
          | Multiplier        |
          +-------------------+
                    |
                    v
          +-------------------+
          | HV RC Post-Filter |
          | 2-Stage           |
          +-------------------+
                    |
                    v
          500–1000 V DC OUTPUT
                    |
                    |
          +---------v---------+
          | Isolated Feedback |
          | OP07 + PC817      |
          +-------------------+
                    |
                    v
          +-------------------+
          | Analog PWM Control|
          +-------------------+

 Independent Protection:
 Primary Auxiliary Winding
          |
          v
 VIN-Independent Peak-to-Peak
 Primary Auxiliary OVP
          |
          v
       SHDN Protection
```

### Main Functional Blocks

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

## 3. Fixed and Provisional Specifications

The design distinguishes between confirmed architectural requirements and specifications awaiting the M1 specification freeze.

### Fixed Specifications

| Parameter | Confirmed Requirement |
|---|---|
| Input | 5–24 V DC |
| Output | 500–1000 V DC adjustable |
| Regulation Architecture | Pure analog closed-loop |
| PWM Generation | Analog |
| Microcontroller | Not used |
| Primary-to-Secondary Isolation | ≥ 6.0 mm |
| Output Adjustment | 10-turn RV1, 50 V/turn |

### Pending M1 Specification Freeze

The following five parameters remain provisional:

| Parameter | Provisional Definition |
|---|---|
| Detector Load | GM tube / PMT / Ionization chamber |
| Maximum Output Current | 1 mA / 1 W working baseline |
| Ripple Ceiling | Pending confirmation |
| Regulation Target | Pending confirmation |
| Final OVP Threshold | Pending confirmation |

**Important:** The 1 mA / 1 W operating point is a working baseline, not a finalized output rating. Simulation results must not be interpreted as confirmation of the final detector-load specification.

### Pre-Routing Hardware Review

Two hardware decisions remain open before final copper routing:

1. **J2 HV Output Connector:** Confirm the appropriate connector between a 5.08 mm terminal block, SHV coaxial jack, or 7.62/10.16 mm HV terminal block.
2. **U5 Isolated DC-DC Upgrade:** Review the existing B0312S-1WR3 SIP-4 footprint against a wide-creepage SIP-7/SMD isolated DC-DC alternative, such as the TRACO TEA1-xxxxHI series.

Final copper routing and Gerber export remain intentionally held pending M1 specification freeze.

---

## 4. LTspice Simulation and Verification

The converter has undergone seven LTspice verification scenarios.

**Simulation File:**

`02_ltspice/IGCAR_HV_LT3757A_1000V_1mA_DCM_v5.cir`

**Verification Status: 7/7 PASS**

### 4.1 Control Loop and Protection Upgrades

The verified simulation incorporates the following improvements:

**PC817 / Voltage-Control Summing Node**

| Component / Parameter | Value |
|---|---:|
| Optocoupler LED Resistor | 15 kΩ |
| R_VC_PU | 47 kΩ |
| R_VC_DN | 15 kΩ |
| G_OP07 | 100 µS |
| R_OP_Z | 47 kΩ |
| C_OP_INT | 33 nF |
| C_OP_HF | 4.7 nF |

**HV Output Filtering**

| Parameter | Value |
|---|---:|
| Filter Stages | 2 |
| Resistance | 2.2 kΩ |
| Capacitance | 22 nF |
| Attenuation at 100 kHz | -59.3 dB |

**Independent Primary Auxiliary OVP**

| Parameter | Value |
|---|---:|
| C_AUX_AC | 22 nF |
| Upper Divider Resistor | 11 kΩ |
| Lower Divider Resistor | 10 kΩ |
| Protection Method | VIN-independent peak-to-peak detection |

### 4.2 Simulation Results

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

**Additional T6 protection result:**

- SHDN minimum voltage: 0.92 V.

**Additional T7 transient results:**

- Load transition: 0.2 ↔ 1.0 mA.
- Output droop: 10.10 V.
- Output overshoot: 10.24 V.

These results represent circuit simulation performance under the specified test conditions, not measured hardware performance.

### 4.3 Simulation Waveform Gallery

All seven simulation waveform images are available in `05_reports/plots/`.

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

## 5. Transformer Design and Magnetics

The flyback transformer is designed around a TDK EFD20 N87 ferrite core.

The transformer design calculations and winding specifications are maintained in:

- `01_calcs/hv_design_calcs.py`
- `01_calcs/EFD20_Transformer_Winding_Spec.md`

### 5.1 Core and Bobbin

| Parameter | Specification |
|---|---|
| Core Manufacturer | TDK |
| Core Type | EFD20 |
| Core Material | N87 |
| Bobbin | B66418B1010D001 |
| Bobbin Configuration | 10-pin horizontal |

### 5.2 Winding Specifications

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

### 5.3 Magnetic Operating Conditions

| Parameter | Value |
|---|---:|
| Switching Frequency | 100 kHz |
| Operating Mode | Deep DCM |
| Total Duty Ratio (D_tot) | 0.374–0.753 |
| Maximum Flux Density (B_max) | 190.1 mT |
| IC Current Limit Operating Point | 51.3% margin below 390 mT at 100°C |
| Window Fill Factor (K_u) | 14.3% |

### 5.4 Transformer Insulation Requirements

| Parameter | Specification |
|---|---|
| Insulation Margin | 3.0 mm margin tape |
| Insulation Material | 3-layer Kapton tape |
| Hi-Pot Test | ≥ 3.0 kVrms / 60 s |
| Hi-Pot Leakage | < 0.5 mA |
| Insulation Resistance | ≥ 100 MΩ at 1000 V DC |

The transformer winding and insulation requirements are documented separately for manufacturing and inspection reference.

---

## 6. KiCad Schematic Design

The electrical schematic is developed in KiCad 10.

**Schematic File:**

`03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_sch`

### 6.1 Schematic Verification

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

### 6.2 Key Schematic Subcircuits

| Reference | Component / Function |
|---|---|
| U5 | B0312S-1WR3 isolated 12 V supply |
| U6 | MCP1792T-3302E/DB thermal-upgraded regulator |
| U7 | TL431 reference and regulation |
| RV1 | 10-turn output voltage adjustment |
| U8 | OP07 buffered 1000:1 voltage monitor |
| J3 | Buffered voltage monitoring output |
| LM339 | Three-LED system status indication |

### 6.3 Thermal Design – U6

The U6 regulator uses the MCP1792T-3302E/DB in an SOT-223-3_TabPin2 package.

The PCB reserves:

- Approximately 410 mm² thermal area.
- 2 oz GND thermal copper.
- At least 250 mm² required thermal pour.
- Approximately 1.3 W thermal design condition at 24 V.

### 6.4 OVP and Status Indication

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

## 7. PCB Floorplan and High-Voltage Isolation

The PCB floorplan is developed in KiCad as a two-layer board with high-voltage isolation and mechanical separation incorporated into the layout.

**PCB Files:**

- `03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_pcb`
- `03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_dru`

### 7.1 PCB Specifications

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

### 7.2 Isolation and Layout Features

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

### 7.3 PCB Floorplan Preview

![KiCad HV PCB Floorplan Preview](05_reports/plots/pcb_floorplan_preview.png)

### 7.4 Custom KiCad Library

Custom footprints are maintained in:

`03_kicad/IGCAR_HV_Supply/igcar_hv.pretty/`

The library includes:

**EFD20 Transformer Footprint**

- Custom 10-pin horizontal footprint.
- 3.75 mm pin pitch.
- 17.5 mm primary-to-secondary row spacing.
- Pin 6 = SEC−.
- Pin 10 = SEC+.
- 15.0 mm HV pin creepage.

**Mornsun Isolated DC-DC Footprint**

- B0312S-1WR3 SIP-4 footprint.

### 7.5 PCB Design Rule Verification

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

## 8. Safety and High-Voltage Bring-Up Procedure

High-voltage testing requires controlled laboratory procedures, suitable isolation, and verified discharge conditions.

The project includes a dedicated bring-up and safety document:

`05_reports/HV_Bringup_and_Safety_SOP.md`

### 8.1 Pre-Power Inspection

The SOP includes:

- IPA flux audit.
- Transformer LCR verification.
- Transformer turns-ratio verification.
- 3.0 kVrms Hi-Pot inspection.
- PCB isolation inspection.

### 8.2 Three-Stage Bring-Up

The prescribed bring-up process is divided into three stages.

| Stage | Description |
|---|---|
| Stage 1 | Primary housekeeping |
| Stage 2 | Secondary analog control |
| Stage 3 | Current-limited HV ramp |

### 8.3 Protection Verification

The procedure includes a controlled auxiliary OVP fault test to verify the independent primary-side protection architecture.

### 8.4 Output Discharge Requirements

For the 27 nF v1.2 output capacitance, the SOP documents the open-circuit bleed-down calculations:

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

## 9. Repository Structure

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

## 10. Engineering Documentation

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

## 11. Reproduction and Verification

The repository includes Python scripts and native engineering files to reproduce the analytical calculations, simulation suite, and KiCad verification.

### 11.1 Transformer Design Calculations

```bash
python 01_calcs/hv_design_calcs.py
```

### 11.2 LTspice Simulation Suite

```bash
python 04_scripts/run_igcar_sim_suite.py
```

### 11.3 KiCad Schematic ERC

```bash
kicad-cli sch erc --exit-code-violations 03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_sch
```

### 11.4 KiCad PCB DRC

```bash
kicad-cli pcb drc 03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_pcb
```

### Required Software

- Python
- LTspice 26
- KiCad 10
- KiCad CLI

---

## 12. Current Engineering Status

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

### Remaining Activities

1. Complete M1 specification freeze.
2. Confirm detector load and maximum output current.
3. Finalize ripple, regulation, and OVP requirements.
4. Resolve J2 connector selection.
5. Review the U5 isolation component upgrade.
6. Proceed with final copper routing after specification confirmation.
7. Complete Gerber generation and subsequent hardware validation.

**Current Design Boundary:** The present verification status establishes analytical, simulated, schematic, and unrouted PCB-floorplan readiness. It does not establish fabricated hardware, physical high-voltage operation, or experimentally validated performance.

---

## 13. Safety and Engineering Disclaimer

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
  <strong>Analog High-Voltage DC–DC Power Supply</strong><br>
  Pure Analog Control • Isolated Feedback • Deep-DCM Flyback • High-Voltage Safety
</p>

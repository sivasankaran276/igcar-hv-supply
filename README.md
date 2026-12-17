# Analog High-Voltage DC–DC Power Supply

**Adjustable 500–1000 V DC Output | 5–24 V DC Input | Pure Analog Control**

![Status](https://img.shields.io/badge/Status-M1_Spec_Freeze_Ready-yellow)
![Simulation](https://img.shields.io/badge/LTspice_v5-7%2F7_PASS-brightgreen)
![Schematic](https://img.shields.io/badge/KiCad_10-v1.2_(0_ERC_Errors)-blue)
![Control](https://img.shields.io/badge/Control-Pure_Analog-purple)
![Architecture](https://img.shields.io/badge/Topology-Isolated_Flyback_+_4x_CW-blue)

An analog-controlled, galvanically isolated high-voltage DC–DC converter designed for **Project 3 IGCAR 2026** (radiation detector bias applications) to generate an adjustable `500–1000 V` DC output from a variable `5–24 V` DC input.

The design combines a `100 kHz` DCM flyback stage, a four-stage Cockcroft–Walton voltage multiplier, pure-analog isolated PI regulation (`OP07` + `PC817`), and independent dual-path overvoltage protection.

> **Development Status (Phase 2 Complete — Ready for M1 Spec Freeze Review):**
> - **LTspice 26 (`v5.cir`):** **7/7 PASS** across all line/load/CTR/fault/load-step corners (`6.6–147.4 mVpp` steady-state ripple, `Vds_Max ≤ 90.9 V`).
> - **KiCad 10 Schematic (`v1.2`):** **0 ERC Errors**, `92` parts across 6 functional zones (`A2`), complete with isolated `+12 V` bias, `TL431` + 10-turn dial, `1000:1` buffered scope monitor, and 3-LED status indicators.
> - **Analytical Magnetics & BOM:** Verified 4-corner DCM script, `EFD20 N87` winding specification (`3 kVrms` Hi-Pot), and sourced BOM with DigiKey/Mouser + India backups.
> - **M1 Spec Freeze Document:** [IGCAR HV Supply Spec Freeze Sheet (M1 v2 PDF)](05_reports/IGCAR_HV_Supply_Spec_Freeze_Sheet_M1_v2.pdf)
> - **M2 HV PCB Foundation (Phase 2D):** `100 × 80 mm` 2-layer (`2 oz` Cu) 92-component 3-zone floorplan with `3.0 mm` milled air-gap slots, custom `EFD20` 10-pin & `B0312S-1WR3` footprints, IPC-2221B / IEC 61010-1 `.kicad_dru` rules (`0` clearance/courtyard DRC violations) — [Floorplan Preview](05_reports/plots/pcb_floorplan_preview.png)
> - **M3 Bench Safety & Bring-Up SOP:** [HV Bring-Up & 1 kV Safety SOP](05_reports/HV_Bringup_and_Safety_SOP.md) (staged LV → Analog → HV bring-up, `T1` Hi-Pot qualification, Aux OVP & bleed-down verification, printable M3 sign-off log)
> - *Final PCB trace routing, fabrication, and bench characterization remain pending M1 guide sign-off.*

### Design Principles

- Pure-analog PWM control using the ADI `LT3757A` (zero microcontroller or firmware in the loop).
- Galvanically isolated flyback architecture (`EFD20 N87`, `10:100:8`).
- Independent secondary-side (`LM339`) and primary-side (`8 T` auxiliary winding) overvoltage protection.
- Zero high-voltage breadboarding.
- PCB insulation and clearance designed to **IPC-2221B / IEC 61010-1**, targeting `≥ 6.0 mm` primary-to-secondary creepage and clearance.

### Provisional Specifications (Pending M1 Spec Freeze)

The following five parameters require engineering-guide sign-off at the **M1 Spec Freeze review** ([05_reports/IGCAR_HV_Supply_Spec_Freeze_Sheet_M1_v2.pdf](05_reports/IGCAR_HV_Supply_Spec_Freeze_Sheet_M1_v2.pdf)) before being locked for PCB layout and long-lead procurement:

| # | Parameter | Current Baseline Value | Freeze Status |
| :---: | :--- | :--- | :--- |
| 1 | **Output Current Target** | `1.0 mA` (`0.2–1.0 mA` step tested) | **Pending M1 Spec Freeze** |
| 2 | **Maximum Output Power Target** | `1.0 W` at `1000 V` DC | **Pending M1 Spec Freeze** |
| 3 | **Intended Detector Load** | GM tube, PMT, or ionization chamber | **Pending M1 Spec Freeze** |
| 4 | **Output Ripple Ceiling** | Simulated `6.6–147.4 mVpp` (`< 500 mVpp` target) | **Pending M1 Spec Freeze** |
| 5 | **Final OVP Ceiling** | `~1080 V` secondary (`LM339`) / `~1371 V` primary backup (`Aux`) | **Pending M1 Spec Freeze** |

---

## 1. System Architecture

### 1.1 Functional Block Diagram

```mermaid
flowchart LR
    A["5–24 V DC Input"] --> B["Input Bulk Cap + LDO/Iso Bias<br/>(MCP1792T-3302E/DB + B0312S-1WR3)"]
    A --> C["LT3757A Analog PWM Controller<br/>(100 kHz DCM + VC Linearizer)"]
    C --> D["150 V N-MOSFET + RCD Snubber"]
    D --> E["EFD20 N87 Flyback Transformer<br/>(Lp = 33 µH, 10:100:8)"]

    E --> F["150 Ω Surge + 4-Stage CW<br/>(10 nF / 2 kV, UF4007)"]
    F --> G["2-Stage RC Post-Filter<br/>2×(2.2 kΩ / 22 nF) + 50 MΩ Bleeder"]
    G --> H["500–1000 V DC Output"]

    F --> J["100 MΩ HV Divider (4×25 MΩ)<br/>+ Buffered 1000:1 Scope Monitor"]
    J --> K["OP07 Type-II PI + TL431 10-Turn Dial<br/>+ PC817 Optocoupler (/15 kΩ)"]
    K --> C

    J --> L["LM339 Quad Comparator<br/>(OVP ~1080 V + 3 Status LEDs)"]
    L --> K

    E --> O["8 T Auxiliary Winding<br/>(VIN-Independent Pk-Pk Rectifier)"]
    O --> P["Primary Backup OVP (6.8 V Zener)<br/>-> SHDN/UVLO < 1.22 V"]
    P --> C
```

### 1.2 Key Design Parameters (`v5.cir` & KiCad `v1.2`)

| Subsystem | Component / Configuration | Verified Design Parameters |
| :--- | :--- | :--- |
| **PWM Controller** | ADI `LT3757A` (`U1`) | `100 kHz` DCM (`R_T = 100 kΩ`), `C_SS = 10 nF`, `C_VC = 4.7 nF` |
| **VC Loop Linearizer** | `R22` / `R23` + `R20` (`PC817` LED) | `R_VC_PU = 47 kΩ` (`INTVCC`), `R_VC_DN = 15 kΩ`, `R_LED = 15 kΩ` |
| **Primary Power Stage** | `150 V` Logic-Level N-MOSFET (`Q1`) | `R_sense = 56 mΩ (1 W)`, RCD snubber `2.2 kΩ (1 W)` / `4.7 nF (250 V)` |
| **Flyback Magnetics** | `EFD20/10/7` `N87` (`T1`) | `L_p = 33 µH`, `10:100:8`, `l_g = 0.089 mm`, `B_max = 190 mT` (`51%` margin) |
| **HV Multiplier** | `150 Ω` surge + 4-Stage Cockcroft–Walton | `8 × 10 nF / 2 kV` ceramic disc, `8 × UF4007` ultrafast diodes |
| **Post-Filter & Bleeder** | 2-Stage RC filter + series bleeder | `2 × (2.2 kΩ / 22 nF, 2 kV)` (`-59.3 dB` @ `100 kHz`), `2 × 25 MΩ` bleeder |
| **HV Feedback Divider** | 4-element series HV chain | `4 × 25 MΩ` (`100 MΩ`) / `250.63 kΩ 0.1%` // `47 pF` (`2.50 V` @ `1000 V`) |
| **Analog PI Error Amp** | `OP07` (`U3`) + `PC817` (`U2`) | Type-II PI (`47 kΩ + 33 nF`), `R21 = 1 kΩ` isolator |
| **Isolated `+12 V` Bias** | `MCP1792T-3302E/DB` (`U6`) + `B0312S-1WR3` (`U5`) | `5–24 V → 3.3 V` SOT-223 LDO (`≥250 mm²` 2 oz GND pour) → `1 W` `3 kV` iso `+12 V` |
| **Setpoint Dial & Ref** | `TL431` (`U7`) + 10-turn `10 kΩ` pot (`RV1`) | `2.50 V` ref + `10 kΩ` stop (`R26`) → `1.25–2.50 V` (`500–1000 V`, `50 V/turn`) |
| **Scope Monitor** | `OP07` follower (`U8`) + `15 kΩ / 10 kΩ 0.1%` | Buffered `1000:1` test point (`J3`, `1.000 V = 1000 V`) |
| **Secondary OVP & LEDs** | Quad `LM339` (`U4A`–`U4D`) | `U4A`: `~1080 V` OVP (`2.70 V` ref); `U4B`–`U4D`: `HV > 50 V` Amber, `HV Ready` Green, `OVP` Red |
| **Primary Backup OVP** | `8 T` Aux winding + Pk-Pk rectifier | `1 kΩ / 1 nF` blanking + `22 nF` / `2×1N4148` + `11 kΩ / 10 kΩ` + `6.8 V` Zener → `SHDN/UVLO` |

---

## 2. Automated LTspice 26 Validation (`v5.cir` — **7/7 PASS**)

All seven worst-case operating, fault, and transient load-step corners are executed automatically via [04_scripts/run_igcar_sim_suite.py](04_scripts/run_igcar_sim_suite.py) against the native `LT3757A` netlist [02_ltspice/IGCAR_HV_LT3757A_1000V_1mA_DCM_v5.cir](02_ltspice/IGCAR_HV_LT3757A_1000V_1mA_DCM_v5.cir).

### 2.1 Simulation Results Summary ([sim_summary.csv](05_reports/sim_summary.csv))

| Test Corner | Mode / Target | Vout Mean | Ripple | MOSFET Vds Max | Ipri Peak | Regulation / Protection Notes | Status |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- | :---: |
| **T1: `5 V → 1000 V`** (Max Duty) | `1000 V`, `1.0 mA` | `991.32 V` | **`37.11 mVpp`** | `57.14 V` | `3.169 A` | `Err = 0.87%` | **PASS** |
| **T2: `24 V → 1000 V`** (Max Stress) | `1000 V`, `1.0 mA` | `991.56 V` | **`94.83 mVpp`** | `90.57 V` | `4.394 A` | `Err = 0.84%` | **PASS** |
| **T3: `5 V → 500 V`** (Min Output) | `500 V`, `1.0 mA` | `491.51 V` | **`6.62 mVpp`** | `57.23 V` | `3.172 A` | `Err = 1.70%` | **PASS** |
| **T4: `24 V → 500 V`** (Min Duty) | `500 V`, `1.0 mA` | `491.97 V` | **`147.43 mVpp`** | `90.90 V` | `4.403 A` | `Err = 1.61%` | **PASS** |
| **T5: `12 V → 1000 V`** (Min CTR `0.4`) | `1000 V`, `1.0 mA` | `992.39 V` | **`27.62 mVpp`** | `67.35 V` | `3.688 A` | `Err = 0.76%` | **PASS** |
| **T6: `12 V` Opto-Open Fault** | Primary Aux OVP | `1363.05 V` | — | `67.39 V` | `3.696 A` | `Peak HV = 1370.9 V`, `SHDN_min = 0.92 V` | **PASS** |
| **T7: `12 V → 1000 V` Load Step** | `0.2 ↔ 1.0 mA` | `996.29 V` | `178.09 mVpp` | `67.16 V` | `3.675 A` | `Droop = 10.10 V`, `Ovr = 10.24 V`, `Hi = 991.7 V` | **PASS** |

*Peak MOSFET drain stress stayed at `≤ 90.9 V` across all corners (`~59 V` margin on a `150 V` MOSFET). These are SPICE simulation results, not physical hardware measurements.*

### 2.2 Simulation Waveform Gallery

<details>
<summary><b>View Verified LTspice v5 Waveforms (T1–T7)</b></summary>

#### T1: 5 V → 1000 V (Max Duty — 37.1 mVpp Ripple)
![T1 Simulation](05_reports/plots/T1_5V_1000V_MaxDuty.png)

#### T2: 24 V → 1000 V (Max Stress — 94.8 mVpp Ripple)
![T2 Simulation](05_reports/plots/T2_24V_1000V_MaxStress.png)

#### T3: 5 V → 500 V (Min Output — 6.6 mVpp Ripple)
![T3 Simulation](05_reports/plots/T3_5V_500V_MinOut.png)

#### T4: 24 V → 500 V (Min Duty — 147.4 mVpp Ripple)
![T4 Simulation](05_reports/plots/T4_24V_500V_MinDuty.png)

#### T5: 12 V → 1000 V (Min CTR 0.4 — 27.6 mVpp Ripple)
![T5 Simulation](05_reports/plots/T5_12V_1000V_MinCTR.png)

#### T6: 12 V Opto-Open Fault (Primary Aux OVP Shutdown)
![T6 Simulation](05_reports/plots/T6_12V_Fault_OptoOpen.png)

#### T7: 12 V → 1000 V Load Step (0.2 ↔ 1.0 mA Transient)
![T7 Simulation](05_reports/plots/T7_12V_1000V_LoadStep.png)

</details>

---

## 3. KiCad 10 Schematic (`v1.2`) & Sourced BOM

| Parameter | Details |
| :--- | :--- |
| **EDA Software** | KiCad 10 (`kicad-cli` automated ERC & BOM export) |
| **Schematic File** | [03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_sch](03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_sch) |
| **Revision & Sheet** | **`v1.2`** · `A2` sheet · 6 functional zones · **`92` components** |
| **ERC Status** | **`0 Errors`** ([05_reports/fab/erc_report.txt](05_reports/fab/erc_report.txt)) |
| **Thermal Management** | `U6` (`MCP1792T-3302E/DB`, `SOT-223-3_TabPin2`) rated for `~1.3 W` at `24 V` with `≥ 250 mm²` 2 oz GND copper pour + thermal vias on Tab Pin 2 |
| **BOM Exports** | Auto-exported [05_reports/fab/bom.csv](05_reports/fab/bom.csv) · Sourced MPNs + India backups in [05_reports/fab/bom_sourced.csv](05_reports/fab/bom_sourced.csv) |

---

## 4. Analytical Design & `EFD20` Magnetics (`01_calcs/`)

- **[01_calcs/hv_design_calcs.py](01_calcs/hv_design_calcs.py):** Reproducible Python verification of 4-corner DCM operation (`D_tot = 0.374–0.753`), `EFD20/10/7` `N87` center-leg air gap (`l_g = 0.089 mm`, `A_L = 330 nH/T²`), peak flux density (`B_max = 190.1 mT` at IC current limit → `51.3%` margin below `390 mT` at `100°C`), copper skin depth (`δ = 0.231 mm`), window fill (`K_u = 14.3%`), Cockcroft–Walton load droop (`50.0 V` at `1 mA`), post-filter attenuation (`-59.3 dB` at `100 kHz`), and RCD snubber loss.
- **[01_calcs/EFD20_Transformer_Winding_Spec.md](01_calcs/EFD20_Transformer_Winding_Spec.md):** Complete layer-by-layer winding buildup (`2 × AWG 28` primary, `AWG 36` 3-layer HV secondary with `3.0 mm` margin tape + inter-layer Kapton, `AWG 32` auxiliary), pinout/dot convention, and electrical/Hi-Pot acceptance criteria (`≥ 3.0 kVrms` for `60 s`).

---

## 5. Repository Structure

```text
igcar-hv-supply/
├── 01_calcs/
│   ├── hv_design_calcs.py                     # 4-corner DCM, EFD20 core, CW droop & snubber calcs
│   └── EFD20_Transformer_Winding_Spec.md      # Fabrication-ready 10:100:8 transformer winding spec
├── 02_ltspice/
│   ├── IGCAR_HV_LT3757A_1000V_1mA_DCM_v4.cir  # Locked Phase 1 baseline (6/6 PASS)
│   └── IGCAR_HV_LT3757A_1000V_1mA_DCM_v5.cir  # Phase 2 low-ripple + load-step netlist (7/7 PASS)
├── 03_kicad/
│   └── IGCAR_HV_Supply/
│       ├── IGCAR_HV_Supply.kicad_sch          # KiCad 10 v1.2 schematic (A2, 6 zones, 0 ERC errors)
│       ├── IGCAR_HV_Supply.kicad_pcb          # 100x80mm 2oz 92-part 3-zone HV PCB floorplan
│       ├── IGCAR_HV_Supply.kicad_pro          # HV netclasses (Default/Primary_Power/HV_Stage/Isolation_Barrier)
│       ├── IGCAR_HV_Supply.kicad_dru          # IPC-2221B / IEC 61010-1 custom HV DRC rules
│       └── igcar_hv.pretty/                   # Local custom footprints (EFD20 10-pin & B0312S-1WR3)
├── 04_scripts/
│   ├── run_igcar_sim_suite.py                 # Parallel 7-test LTspice 26 runner & plotter
│   ├── upgrade_kicad_sch_v12.py               # Reproducible v1.1 -> v1.2 schematic builder
│   └── build_kicad_release.bat                # Automated KiCad 10 DRC, Gerber, Drill & BOM export
├── 05_reports/
│   ├── IGCAR_HV_Supply_Spec_Freeze_Sheet_M1_v2.pdf  # M1 Spec Freeze review sheet
│   ├── HV_Bringup_and_Safety_SOP.md           # Staged M3 HV bring-up, 1 kV safety SOP & sign-off log
│   ├── sim_summary.csv                        # 7/7 LTspice v5 summary metrics
│   ├── plots/                                 # T1–T7 waveforms + PCB floorplan preview PNG/SVG
│   └── fab/
│       ├── erc_report.txt                     # KiCad 10 ERC report (0 Errors)
│       ├── drc_report.txt                     # KiCad 10 HV DRC report (0 clearance/courtyard errors)
│       ├── bom.csv                            # Auto-exported 92-part KiCad BOM
│       └── bom_sourced.csv                    # Sourced 55-line BOM (DigiKey/Mouser + India backups)
└── README.md
```

---

## 6. Windows CLI Quick Start

### Prerequisites
- Windows 10/11, **LTspice 26**, **KiCad 10**, **Python 3** (`spicelib`, `numpy`, `pandas`, `matplotlib`), **Git**

```powershell
# 1. Run the 7-test LTspice 26 validation suite (parallel)
python .\04_scripts\run_igcar_sim_suite.py --workers 4

# 2. Run analytical DCM, EFD20 core & CW design calculations
python .\01_calcs\hv_design_calcs.py

# 3. Run KiCad 10 automated ERC/DRC/BOM export
.\04_scripts\build_kicad_release.bat
```

---

## 7. Development Milestones

| Milestone | Description | Status |
| :---: | :--- | :---: |
| **M1** | Literature review, M1 Spec Freeze Sheet (`v2`) & guide sign-off | **Ready for Review** |
| **BOM Freeze** | Post-M1 spec lock & long-lead HV component order (`bom_sourced.csv`) | Pending M1 |
| **M2** | KiCad 10 HV PCB layout, IPC-2221B / IEC 61010-1 clearance review & 0-error DRC | Pending M1 |
| **M3** | Staged `500–1000 V` hardware characterization & dual-OVP bench validation | Pending M2 |
| **M4** | Final report, presentation & IGCAR / PTU viva demonstration | Pending M3 |

---

## 8. High-Voltage Safety Notice

**WARNING: HIGH VOLTAGE — POTENTIALLY LETHAL**

This design generates **up to `1000 V` DC**. High-voltage capacitors retain hazardous stored charge even after input power is removed.

1. Never breadboard the high-voltage multiplier or output stage.
2. Enforce `≥ 6.0 mm` primary-to-secondary creepage and clearance (IPC-2221B / IEC 61010-1).
3. Use series-rated HV resistors (`4 × 25 MΩ` divider, `2 × 25 MΩ` bleeder) and `≥ 2 kV` capacitors.
4. Always verify complete capacitor discharge before handling hardware.
5. Perform live HV testing only with properly rated differential/HV probes under qualified supervision.
6. Follow the full bench checklist and printable M3 test log in **[05_reports/HV_Bringup_and_Safety_SOP.md](05_reports/HV_Bringup_and_Safety_SOP.md)** before energizing any hardware.

**Simulation success does not establish physical hardware safety or operational reliability.**

---

**Repository:** https://github.com/sivasankaran276/igcar-hv-supply

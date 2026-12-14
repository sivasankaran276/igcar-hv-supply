# Analog High-Voltage DC–DC Power Supply (`5–24 V` → `500–1000 V`)

Pure-analog, galvanically isolated high-voltage (HV) DC–DC power supply developed for **Project 3 IGCAR 2026** (radiation detector bias applications such as GM tubes, PMTs, and ionization chambers). The architecture uses **zero microcontroller logic** in the control loop and enforces strict **IPC-2221B / IEC 61010-1** isolation clearances (`≥ 6.0 mm` primary-to-secondary creepage and clearance) with zero breadboarding of the HV stage.

> **Status:** Pre-M1 Baseline Verified — **6/6 LTspice 26 Automated Tests PASS** · **KiCad 10 Schematic ERC: 0 Errors / 0 Warnings**
> *Note: Output current (`1 mA` / `1 W` at `1000 V`), detector load, ripple ceiling, and final OVP threshold remain provisional until Milestone 1 (18 Dec 2026) specification freeze.*

---

## System Architecture

```mermaid
flowchart LR
    VIN["5–24 V DC Input"] --> PRI["LT3757A PWM (100 kHz DCM)<br/>150 V N-MOSFET + RCD Snubber"]
    PRI --> XFMR["EFD20 N87 Flyback<br/>Lp = 33 µH (10:100:8)"]
    XFMR -->|"HV Secondary (100T)"| CW["150 Ω Surge + 4-Stage CW<br/>(10 nF / 2 kV, UF4007)"]
    CW --> FILT["Post-Filter (2.2 kΩ / 10 nF)<br/>+ 2×25 MΩ Bleeder"]
    FILT --> VOUT["500–1000 V DC Output"]
    CW --> DIV["100 MΩ HV Divider<br/>(4×25 MΩ Series + 250.63 kΩ)"]
    DIV --> LOOP["OP07 Type-II PI + 1 kΩ<br/>LM339 OVP (~1080 V)"]
    LOOP -->|"PC817 Optocoupler"| PRI
    XFMR -->|"Aux Winding (8T)"| OVP["Primary Aux OVP<br/>(6.8 V → SHDN/UVLO < 1.22 V)"]
    OVP --> PRI
```

### Key Design Parameters (Verified Baseline)

| Subsystem | Implementation | Key Values |
| :--- | :--- | :--- |
| **PWM Controller** | ADI `LT3757A` (native `2.9–40 V` input) | `f_sw = 100 kHz` (`R_T = 100 kΩ`), `C_SS = 10 nF`, `C_VC = 4.7 nF` |
| **Primary Power Stage** | `150 V` Logic-Level N-MOSFET + RCD Snubber | `R_sense = 56 mΩ (1 W)`, `R_snub = 2.2 kΩ`, `C_snub = 4.7 nF` |
| **Flyback Magnetics** | `EFD20 N87` 3-winding transformer | `L_p = 33 µH`, `N_p : N_s : N_aux = 10 : 100 : 8` |
| **HV Multiplier & Filter** | 4-stage Cockcroft–Walton + RC post-filter | `R_surge = 150 Ω`, `C_CW = 10 nF / 2 kV`, `UF4007`, `R_post = 2.2 kΩ`, `C_out = 10 nF / 2 kV`, `2×25 MΩ` bleeder |
| **Isolated Feedback** | `4×25 MΩ` HV divider + `OP07` PI + `PC817` | `R_bot = 250.63 kΩ // 220 pF`, `R_Z = 100 kΩ`, `C_INT = 100 nF`, `R_iso = 1 kΩ` |
| **Dual OVP Protection** | Secondary `LM339` + Primary `8 T` Aux Winding | Secondary `~1080 V`; Primary Aux `1 kΩ / 2.2 nF` blanking + `6.8 V` clamp → `SHDN/UVLO` |

---

## Automated LTspice 26 Validation (`6/6 PASS`)

All six worst-case operating and fault corners are executed automatically via `04_scripts/run_igcar_sim_suite.py` against the native `LT3757A` SPICE netlist (`02_ltspice/IGCAR_HV_LT3757A_1000V_1mA_DCM_v4.cir`):

| Test Corner | Target / Mode | Vout Mean | Regulation / Fault | Vds Max | Ipri Peak | Status |
| :--- | :--- | ---: | ---: | ---: | ---: | :---: |
| **T1: 5 V → 1000 V** (Max Duty) | `1000 V`, `1 mA` | `976.83 V` | `2.32% err` | `55.21 V` | `2.957 A` | **PASS** |
| **T2: 24 V → 1000 V** (Max Stress) | `1000 V`, `1 mA` | `992.25 V` | `0.77% err` | `89.56 V` | `4.382 A` | **PASS** |
| **T3: 5 V → 500 V** (Min Output) | `500 V`, `1 mA` | `491.54 V` | `1.69% err` | `56.38 V` | `3.045 A` | **PASS** |
| **T4: 24 V → 500 V** (Min Duty) | `500 V`, `1 mA` | `493.16 V` | `1.37% err` | `90.03 V` | `4.393 A` | **PASS** |
| **T5: 12 V → 1000 V** (Min CTR `0.4`) | `1000 V`, `1 mA` | `992.21 V` | `0.78% err` | `66.98 V` | `3.670 A` | **PASS** |
| **T6: 12 V Opto-Open Fault** | Backup Aux OVP | `1397.5 V pk` | `SHDN = 0.86 V` | `67.07 V` | `3.679 A` | **PASS** |

*Peak MOSFET drain stress stayed at `≤ 90.0 V` across all corners (`60 V` margin on a `150 V` device). Full CSV results are logged in [05\_reports/sim\_summary.csv](https://www.google.com/search?q=05_reports%2Fsim_summary.csv) with plots in [05\_reports/plots/](https://www.google.com/search?q=05_reports%2Fplots%2F).*

&lt;details&gt;
&lt;summary&gt;&lt;strong&gt;View Verified LTspice Waveforms (T1–T6)&lt;/strong&gt;&lt;/summary&gt;

| T1: 5 V → 1000 V | T2: 24 V → 1000 V |
| :---: | :---: |
|  |  |

| T3: 5 V → 500 V | T4: 24 V → 500 V |
| :---: | :---: |
|  |  |

| T5: 12 V → 1000 V (Min CTR) | T6: Opto-Open Runaway Fault (Aux OVP) |
| :---: | :---: |
|  |  |

&lt;/details&gt;

---

## KiCad 10 Schematic & Release Automation

- **Schematic:** `03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_sch` (A3 layout with 4 functional zones, graphic galvanic isolation barrier, pre-assigned footprints, and series HV resistor chains).
- **Electrical Rules Check (ERC):** **0 Errors, 0 Warnings** verified via `kicad-cli sch erc` ([05\_reports/fab/erc\_report.txt](https://www.google.com/search?q=05_reports%2Ffab%2Ferc_report.txt)).
- **Auto-Exported BOM:** [05\_reports/fab/bom.csv](https://www.google.com/search?q=05_reports%2Ffab%2Fbom.csv) generated via `04_scripts/build_kicad_release.bat`.

---

## Repository Structure

```text
igcar-hv-supply/
├── 01_calcs/          # Analytical design sheets (4-corner DCM, EFD20 core, CW impedance)
├── 02_ltspice/        # Verified native LT3757A SPICE netlist (v4.cir)
├── 03_kicad/          # KiCad 10 schematic, netclasses & HV PCB layout
├── 04_scripts/        # Automated LTspice runner (Python) & KiCad 10 CLI release script
└── 05_reports/        # sim_summary.csv, waveform PNGs, ERC report, BOM & fabrication outputs
```

---

## Quick Start (Windows CLI)

### 1. Re-run the 6-Corner LTspice Validation Suite
Requires **LTspice 26** and Python (`spicelib`, `numpy`, `pandas`, `matplotlib`):
```powershell
python .\04_scripts\run_igcar_sim_suite.py
```

### 2. Run KiCad 10 Automated ERC, DRC, Gerber & BOM Export
Requires **KiCad 10 CLI** (`kicad-cli.exe`):
```powershell
.\04_scripts\build_kicad_release.bat
```

---

## Schedule & Milestones

| Gate | Target Date | Deliverable |
| :--- | :--- | :--- |
| **M1** | 18 Dec 2026 | Literature Review, M1 Spec Freeze Sheet & Guide Sign-Off |
| **BOM Freeze** | 31 Dec 2026 | Final Post-Filter Tuning & Long-Lead HV Component Order |
| **M2** | 14 Jan 2027 | KiCad 10 HV PCB Zero-Error DRC & Gerber Release to Fab |
| **M3** | 14 Feb 2027 | Staged 500–1000 V Hardware Characterization & Dual-OVP Verification |
| **M4** | 28 Feb 2027 | Final Report, Presentation & IGCAR / PTU Viva Demo |

---

## High-Voltage Safety Notice

This design generates **up to `1000 V` DC**. Never assemble or test the high-voltage multiplier or output stage on a solderless breadboard. Always enforce IPC-2221B / IEC 61010-1 creepage and clearance (`≥ 6.0 mm` across the isolation barrier), split HV sense/bleeder resistors across multiple series-rated packages, and verify full capacitor discharge before handling hardware.

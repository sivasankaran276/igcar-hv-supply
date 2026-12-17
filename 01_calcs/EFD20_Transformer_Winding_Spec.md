# EFD20/10/7 (N87) 3-Winding Flyback Transformer Winding Specification (`T1`)

**Project:** Project 3 IGCAR 2026 — Analog HV DC–DC Power Supply (`5–24 V → 500–1000 V`, `1 mA`)  
**Schematic Reference:** `T1` (`EFD20_N87_33uH_10:100:8`)  
**Verified Against:** `02_ltspice/IGCAR_HV_LT3757A_1000V_1mA_DCM_v5.cir` (`7/7 PASS`) & `01_calcs/hv_design_calcs.py`

---

## 1. Mechanical Core, Bobbin & Hardware

| Item | Specification | Recommended MPN (TDK / EPCOS) | Notes |
| :--- | :--- | :--- | :--- |
| **Core Half A (Gapped)** | `EFD20/10/7`, Ferrite `N87`, `g ≈ 0.10 mm` (`A_L ≈ 315–330 nH/T²`) | `B66417G0100X187` (or custom-grind `0.089 mm` center leg) | `A_e = 31.0 mm²`, `l_e = 47.0 mm`, `B_sat(100°C) = 390 mT` |
| **Core Half B (Ungapped)** | `EFD20/10/7`, Ferrite `N87`, ungapped | `B66417U0000X187` | Pair 1 gapped + 1 ungapped half |
| **Bobbin** | `EFD20` horizontal 8-pin THT/SMD bobbin (`4+4` pins, `≥ 6.0 mm` pri-sec) | `B66418B1008D001` (THT) or `B66418W1008D001` (SMD) | Usable winding width `≈ 11.4 mm`, window `A_w ≈ 22 mm²` |
| **Yoke / Clip** | `EFD20` stainless-steel spring clip (2 pcs) | `B66418B2000X000` | Secure core halves after `L_p` trim |
| **Insulation Tape** | `0.05 mm` (2 mil) Polyimide (Kapton) or Polyester (`3M #1350F-1`), `11 mm` width | `3M 1350F-1` / `Kapton HN 2 mil` | `≥ 5.5 kV` dielectric strength per layer |
| **Margin Tape** | `2.5–3.0 mm` polyester margin barrier tape (both cheeks of HV secondary) | `3M #44` / `Nomex` margin tape | Enforces `≥ 6.0 mm` creepage (IEC 61010-1) |
| **Varnish** | Vacuum-impregnated insulating varnish (optional for corona suppression) | `Dolph's BC-359` / `MG Chemicals 4226` | Recommended for `1000 V` continuous duty |

---

## 2. Pinout & Phasing (Dot Convention)

> **CRITICAL:** Maintain exact winding direction (clockwise viewed from Pin 1 side). Reversing `SEC` or `AUX` polarity breaks flyback energy transfer and disables Primary Aux OVP.

| Winding | Start Pin (**Dot ●**) | Finish Pin | Schematic Net (Start → Finish) | Turns | Wire Gauge |
| :--- | :---: | :---: | :--- | :---: | :--- |
| **Primary (`PRI`)** | Pin 1 | Pin 2 | `VIN` → `SW_NODE` | **10 T** | `2 × AWG 28` bifilar (enameled Class H `180°C`, `Ø 0.321 mm` bare) |
| **Auxiliary (`AUX`)** | Pin 3 | Pin 4 | `AUX_SW` → `GND` (Primary side) | **8 T** | `1 × AWG 32` (enameled Class H, `Ø 0.202 mm` bare) |
| **Secondary (`SEC`)** | Pin 8 | Pin 5 | `SEC_RAW` → `GND_ISO` (Isolated HV side) | **100 T** | `1 × AWG 36` (enameled Class H `Ø 0.127 mm` or `TIW` equivalent) |

*Leave Pins 6 and 7 **unpopulated / clipped** on the secondary side to maximize creepage distance between `SEC_RAW` (Pin 8, `~270 Vpp` AC) and `GND_ISO` (Pin 5).*

---

## 3. Layer-by-Layer Winding Buildup (Innermost → Outermost)

1. **Layer 1 — Primary (`PRI`, 10 Turns):**
   - Wind `10 T` of **2× parallel AWG 28** (`20` conductors side-by-side ≈ `7.2 mm` width) cleanly across the full bobbin width from Pin 1 (Start ●) to Pin 2 (Finish).
   - Skin depth at `100 kHz` is `δ = 0.231 mm` (`2δ = 0.461 mm > 0.321 mm`), so `2 × AWG 28` eliminates skin-effect AC resistance while keeping `J_pri = 2.60 A/mm²`.
2. **Primary-to-Secondary Reinforced Insulation Barrier:**
   - Apply **3 full turns** of `0.05 mm` Kapton/Polyester tape (`> 15 kV` breakdown) spanning wall-to-wall.
   - Apply **`3.0 mm` margin tape** on BOTH bobbin flanges before starting the secondary winding (reduces usable secondary width to `5.4 mm`, guaranteeing `≥ 6.0 mm` creepage without relying solely on solder-mask).
3. **Layers 2–4 — HV Secondary (`SEC`, 100 Turns):**
   - Wind `100 T` of **AWG 36** (`Ø 0.152 mm` insulated) in **3 smooth bank layers** (`~34 T + 34 T + 32 T` across `5.4 mm` between margin tapes) from Pin 8 (Start ●) to Pin 5 (Finish).
   - Place **1 turn of `0.05 mm` Kapton tape** between EVERY secondary layer (`Layer 2 → 3` and `Layer 3 → 4`) to keep inter-layer voltage stress `< 100 V` and prevent turn-to-turn corona.
   - Sleeve secondary lead-outs to Pins 5 & 8 with `PTFE` tubing (`AWG 28` wall).
4. **Secondary-to-Auxiliary Reinforced Insulation Barrier:**
   - Apply **3 full turns** of `0.05 mm` Kapton tape over the completed secondary winding (covering the margin tapes completely).
5. **Layer 5 — Primary Auxiliary OVP (`AUX`, 8 Turns):**
   - Wind `8 T` of **AWG 32** spaced evenly across the center of the bobbin from Pin 3 (Start ●) to Pin 4 (Finish).
   - *Note:* `AUX` is referenced to Primary `GND` (`Pin 4 → GND`, `Pin 3 → AUX_SW`), so it sits on the primary pin side (`Pins 3–4`), separated from `SEC` (`Pins 5, 8`) by the reinforced 3-layer Kapton barrier.
6. **Outer Wrap & Core Assembly:**
   - Apply **2 turns** of outer Kapton tape.
   - Assemble the gapped (`0.089–0.10 mm` center leg) and ungapped `EFD20 N87` core halves, verify `L_p = 33.0 µH ± 10%` on an LCR meter at `100 kHz`, and lock with the two `EFD20` spring clips (or thin epoxy on outer legs only — never in the center gap).

---

## 4. Electrical Acceptance & Safety Test Criteria

| Test Parameter | Conditions | Target / Limit |
| :--- | :--- | :--- |
| **Primary Inductance (`L_p`)** | Pins 1–2, `100 kHz`, `0.1 Vrms`, secondary & aux open | **`33.0 µH ± 10%`** (`29.7–36.3 µH`) |
| **Secondary Inductance (`L_s`)** | Pins 8–5, `100 kHz`, `0.1 Vrms`, primary & aux open | **`3.30 mH ± 10%`** (`2.97–3.63 mH`) |
| **Auxiliary Inductance (`L_aux`)** | Pins 3–4, `100 kHz`, `0.1 Vrms` | **`21.1 µH ± 12%`** |
| **Primary Leakage (`L_lk`)** | Pins 1–2, `100 kHz`, Pins 8–5 shorted | **`≤ 0.85 µH`** (`k ≥ 0.975`; sim uses `0.495 µH`, `k = 0.985`) |
| **Primary DC Resistance (`DCR_p`)** | Pins 1–2, 4-wire Kelvin | **`≤ 60 mΩ`** |
| **Secondary DC Resistance (`DCR_s`)** | Pins 8–5, 4-wire Kelvin | **`≤ 3.5 Ω`** |
| **Saturation Flux Margin** | `I_lim = 1.79 A` (`R_sense = 56 mΩ`) | `B_max = 190.1 mT` (`51.3%` margin below `390 mT` at `100°C`) |
| **Dielectric Withstand (Hi-Pot)** | `(Pins 1–4 tied)` vs `(Pins 5, 8 tied)`, `50 Hz`, `60 s` | **`≥ 3.0 kVrms`**, leakage `< 0.5 mA`, zero arcing |
| **Insulation Resistance** | `(Pins 1–4 tied)` vs `(Pins 5, 8 tied)`, `1000 VDC` | **`≥ 100 MΩ`** |
| **Copper Window Fill (`K_u`)** | `3.14 mm²` copper in `22.0 mm²` window | **`14.3%`** (leaves `85.7%` for reinforced insulation) |

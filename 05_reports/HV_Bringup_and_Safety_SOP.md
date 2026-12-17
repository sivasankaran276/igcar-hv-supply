# High-Voltage Bring-Up & 1 kV Bench Safety Standard Operating Procedure (SOP)

**Project:** Project 3 IGCAR 2026 — Analog HV DC–DC Power Supply (`5–24 V DC → 500–1000 V DC`, `1.0 mA`, Pure Analog Control)  
**Document ID:** `IGCAR-HV-SOP-M3-v1.0`  
**Applicable Hardware Baseline:**
- **Schematic:** `03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_sch` (`v1.2`, 92 components, 0 ERC errors)
- **PCB Floorplan & DRC:** `03_kicad/IGCAR_HV_Supply/IGCAR_HV_Supply.kicad_pcb` (`100 × 80 mm`, 2-layer, `2 oz` Cu, `3.0 mm` milled air-gap slots, `≥ 6.0 mm` Pri–Sec isolation, `≥ 3.0 mm` HV–HV clearance)
- **Reference Simulation:** `02_ltspice/IGCAR_HV_LT3757A_1000V_1mA_DCM_v5.cir` & `05_reports/sim_summary.csv` (`7/7 PASS`)
- **Magnetics Spec:** `01_calcs/EFD20_Transformer_Winding_Spec.md` (`EFD20/10/7` `N87`, `10:100:8`, `L_p = 33 µH`)
- **Sourced BOM:** `05_reports/fab/bom_sourced.csv`

> **DANGER — LETHAL HIGH VOLTAGE (UP TO 1000 V DC / 1370 V PEAK OVP)**
>
> This assembly generates up to **1000 V DC** in normal operation and up to **~1371 V DC** during controlled primary backup OVP fault tests. High-voltage ceramic capacitors (`C9–C17`, `10–22 nF / 2 kV`) store **`13.5–29.4 mJ`** and retain hazardous voltage after input power is removed.
>
> - **ZERO-BREADBOARD RULE:** Under no circumstances shall the flyback secondary, Cockcroft–Walton multiplier (`C9–C16`, `D4–D11`), HV post-filter (`R11`, `C17`), or HV divider/bleeder (`R12–R17`) be assembled or tested on a solderless breadboard or perfboard without verified `≥ 6.0 mm` primary-to-secondary isolation and `≥ 3.0 mm` HV-to-HV spacing.
> - **NO LIVE PROBING RULE:** Never apply handheld standard DMM probes or bare oscilloscope tips to the Secondary HV zone (`X > 95.5 mm`, `Y < 79 mm`) while energized. All routine live monitoring must use either the buffered `1000:1` test point **`J3`** (`1.000 V = 1000 V`) or a fixed-clip `1000:1` (`≥ 2 kV`) HV attenuator/differential probe installed **before** power-on.
> - **TWO-PERSON / SUPERVISED RULE:** Live tests above `50 V DC` (Stage 3 and Section 3) require a qualified buddy/supervisor present and an accessible emergency power cut-off switch.

---

## 1. Pre-Power Visual, Continuity, Magnetics & Isolation Checks

**Do not connect any power supply until every item in Sections 1.1–1.4 is signed off as PASS.**

### 1.1 Mandatory Lab Equipment, PPE & Bench Setup

| Item | Minimum Specification / Requirement | Verification |
| :--- | :--- | :--- |
| **Primary Bench PSU** | Adjustable `0–30 V DC` with **hard current limiting** (`I_lim` settable `50 mA` to `1.5 A`) and output enable switch | Verify CC limit trips cleanly into a short before connecting `J1` |
| **HV Measurement Probe** | `1000:1` HV probe (`≥ 2 kV DC`, `R_in ≥ 100 MΩ`, e.g., Fluke `80K-6` / Tektronix `P6015A`) **and/or** isolated scope on buffered monitor **`J3`** (`1.000 V/kV`, `R29 = 15 kΩ`, `R30 = 10 kΩ`) | Verify zero/calibration and confirm ground clip connects **only** to `GND_ISO` (never Primary `GND`) |
| **HV Dummy Load** | **`1.00 MΩ ± 1%`, `≥ 5 W`** HV-rated non-inductive resistor (or `4 × 250 kΩ / 2 W` HV series string rated `≥ 2 kV` total) + switchable `1.25 MΩ` / `5 MΩ` load-step branch (`0.2 ↔ 1.0 mA` for Test `T7`) | Measure exact cold resistance on DMM (`1.00 MΩ ± 1%`); check `P_diss = 1.0 W` at `1000 V` (`5×` derating) |
| **HV Discharge Wand** | Insulated `≥ 5 kV` probe rod containing a **`1.0 MΩ / 5 W` HV series resistor** (`I_peak = 1.0 mA` at `1000 V`, `τ = 49 ms`) clipped permanently to `J2` Pin 1 (`GND_ISO`) | Verify `1.0 MΩ` end-to-end continuity on DMM before every session |
| **Physical Enclosure / Cover** | Clear **polycarbonate / acrylic safety cover (`≥ 3 mm` thick)** over the PCB during all Stage 3 & Fault runs, with an insulated alignment slot for `RV1` (non-conductive ceramic/plastic trimpot screwdriver only) | Confirm cover completely prevents accidental hand/tool contact with HV zone |
| **PPE & Bench Hygiene** | Safety glasses, ESD mat **removed** from beneath HV PCB (place PCB on clean dry FR4/acrylic standoffs via `H1–H4` M3 NPTH holes), dry hands, jewelry/watches removed, one-hand rule during adjustments | Inspect bench surface for stray wire clippings, solder balls, or conductive tools |

### 1.2 PCB Visual Inspection, Flux Cleaning & Isolation Barrier Audit

Perform under `10×–20×` stereo magnification before soldering `T1` (and again after soldering `T1`):

1. **Ultrasonic / IPA Flux Removal (Critical for 1 kV Surface Creepage):**
   - Clean the entire board thoroughly with `≥ 99%` anhydrous isopropyl alcohol (IPA) and a lint-free ESD brush, paying extreme attention to:
     - The `6.0 mm` copper-free isolation corridor (`X = 89.0–95.0 mm`, `ISO_BARRIER_KEEPOUT`) on **both `F.Cu` and `B.Cu`**.
     - Inside and around both `3.0 mm` milled air-gap slots (`Edge.Cuts`) beneath `T1` (`EFD20`) and `U2` (`PC817`), and the solid FR4 bridge under `U5` (`B0312S-1WR3`).
     - Between adjacent Cockcroft–Walton pads (`C9–C16`, `D4–D11`), `R10`, `R11`, `C17`, `J2`, and underneath the 6× `1206` HV resistors (`R12–R17`, `25 MΩ`).
   - Dry with clean compressed air and bake at `60 °C` for `15 min` (or air-dry `≥ 30 min`) to eliminate trapped moisture/ionic flux residue that causes corona, surface tracking, or divider drift (`R14–R17 = 100 MΩ` is highly sensitive to flux leakage!).
2. **Component Polarity & Orientation Audit:**
   - **Isolation-Straddling Parts:**
     - `T1`: Pin 1 silkscreen dot on **Primary side** (`X = 83.25 mm`); Secondary pins `6 & 10` on **Secondary side** (`X = 100.75 mm`). Verify unused pins `3, 7, 8, 9` are clipped/unpopulated to maximize HV creepage (`15.0 mm` between `Pin 6 GND_ISO` and `Pin 10 SEC_RAW`).
     - `U2` (`PC817`, DIP-4): **Rotated `180°`** — Pins 1–2 (LED anode/cathode) on **Secondary side**, Pins 3–4 (emitter/collector) on **Primary side**.
     - `U5` (`B0312S-1WR3`, SIP-4): Pin 1 dot (`GND`) & Pin 2 (`V3V3_PRI`) on **Primary side**; Pin 3 (`GND_ISO`) & Pin 4 (`V12_ISO`) on **Secondary side**.
   - **Semiconductors & Polarized Capacitors:**
     - `C1` (`100 µF / 35 V` electrolytic) polarity matches `+VIN` / `GND`.
     - `Q1` (`IRFR4615PBF` / `FDD86252`, `150 V` N-MOSFET, TO-252-2) and `U6` (`MCP1792T-3302E/DB`, SOT-223 Tab Pin 2 soldered cleanly with solid thermal vias to `≥ 250 mm²` 2 oz GND pour).
     - `D1` (`UF4007` snubber): cathode (`K` band) to `SNUB_NODE`, anode to `SW_NODE`.
     - `D4–D11` (`8 × UF4007` CW multiplier): verify alternating cathode bands match schematic (`D4, D6, D8, D10` cathodes toward top A-rail; `D5, D7, D9, D11` cathodes toward bottom B-rail).
     - `D2, D12` (`1N4148`), `D3` (`BZX84C6V8` 6.8 V Zener cathode to `AUX_OVP_DC`), `U7` (`TL431` SOT-23 pinout verified against exact manufacturer datasheet — TI `TL431AIDBZR` Pin 1=K, Pin 2=REF, Pin 3=A vs KiCad symbol; **confirm footprint pinout before soldering!**), `U1`, `U3`, `U4`, `U8` Pin 1 notches, and `D14/D15/D16` LED cathode markings.
3. **Cold Resistance & Short-Circuit Checks (Power OFF, `T1` Unpopulated):**
   - `VIN` (`J1.1`) to `GND` (`J1.2`): must read `> 10 kΩ` after `C1`/`C20` charge (no dead short).
   - `V3V3_PRI` (`C21+`) to `GND`: `> 1 kΩ`.
   - `V12_ISO` (`C22+`) to `GND_ISO`: `> 2 kΩ`.
   - **Galvanic Isolation Check (Primary `GND` to Secondary `GND_ISO`):** must read **open circuit (`> 40 MΩ` on DMM, `≥ 100 MΩ` on `1000 V DC` megohmmeter)** with `T1`, `U2`, and `U5` populated.

### 1.3 Transformer `T1` (`EFD20/10/7 N87`, `10:100:8`) Pre-Solder Qualification

Verify `T1` **on the bench before soldering into the PCB** per `01_calcs/EFD20_Transformer_Winding_Spec.md`.  
*(Pin mapping below reflects the 10-pin PCB bobbin `TDK B66418B1010D001`; 8-pin winding-spec equivalents are shown in parentheses.)*

| Check ID | Measurement | Test Pins (10-Pin PCB / *8-Pin Spec*) | Test Conditions | Acceptance Criteria |
| :---: | :--- | :---: | :--- | :--- |
| **M-1** | Primary Inductance (`L_p`) | `1 – 2` (*1 – 2*) | LCR meter, `100 kHz`, `0.1 Vrms`, Sec & Aux open | **`33.0 µH ± 10%`** (`29.7–36.3 µH`) |
| **M-2** | Secondary Inductance (`L_s`) | `10 – 6` (*8 – 5*) | LCR meter, `100 kHz`, `0.1 Vrms`, Pri & Aux open | **`3.30 mH ± 10%`** (`2.97–3.63 mH`) |
| **M-3** | Auxiliary Inductance (`L_aux`) | `4 – 5` (*3 – 4*) | LCR meter, `100 kHz`, `0.1 Vrms`, Pri & Sec open | **`21.1 µH ± 12%`** (`18.6–23.7 µH`) |
| **M-4** | Primary Leakage (`L_lk`) | `1 – 2` (*1 – 2*) | LCR meter, `100 kHz`, **Sec pins shorted** | **`≤ 0.85 µH`** (`k ≥ 0.975`; sim `0.495 µH`, `k = 0.985`) |
| **M-5** | Winding DC Resistance (`DCR`) | `1–2`, `10–6`, `4–5` | 4-wire Kelvin milliohmmeter | `DCR_p ≤ 60 mΩ`, `DCR_s ≤ 3.5 Ω`, `DCR_aux ≤ 0.5 Ω` |
| **M-6** | Turns Ratio & Dot Phasing | Drive `1–2`, measure `10–6` & `4–5` | Function generator **`1.00 Vrms`, `100 kHz` sine** on `1–2`; 2-ch scope | `V(10–6) = 10.0 Vrms ± 3%` **in phase** (`0°`) with `V(1–2)`; `V(4–5) = 0.80 Vrms ± 5%` **in phase** (`0°`) with `V(1–2)`. **STOP if inverted (`180°`) — reversed phasing disables flyback energy transfer or Primary Aux OVP!** |
| **M-7** | Hi-Pot Dielectric Withstand | `(1, 2, 4, 5 tied)` vs `(6, 10 tied)` | **`3.0 kVrms` (`50 Hz`) for `60 s`** (or `4.2 kVDC` per IEC 61010-1) | **Leakage `< 0.5 mA`, zero arcing/corona/breakdown** |
| **M-8** | Insulation Resistance (`IR`) | `(1, 2, 4, 5 tied)` vs `(6, 10 tied)` | `1000 V DC` megohmmeter, `60 s` | **`≥ 100 MΩ`** |

---

## 2. Staged Bring-Up Sequence (`LV Housekeeping → Secondary Analog → Closed-Loop HV`)

Bring the board up strictly in three sequential stages. **Do not advance to the next stage until all pass criteria for the current stage are verified.**

---

### Stage 1 — Primary Housekeeping & Controller Only (Zero HV Present)

**Configuration:** Leave **`T1` unpopulated** (or lift `Q1` Drain / remove `R6` so no flyback HV energy can be generated). Keep `J2` disconnected. Set primary bench PSU to **`5.0 V`, `I_lim = 150 mA`**.

1. **Power-On & `U6` (`MCP1792T-3302E/DB`) 3.3 V LDO Verification:**
   - Enable bench PSU at `VIN = 5.0 V`. Confirm input current is **`60–110 mA`** (normal `U5` + secondary analog quiescent draw; if `> 150 mA` hits current limit, power off immediately and inspect for shorts).
   - Measure `V3V3_PRI` across `C21`: must be **`3.30 V ± 2%` (`3.23–3.37 V`)**.
2. **`U5` (`B0312S-1WR3`) Isolated `+12 V` Rail Check:**
   - Measure `V12_ISO` across `C22` (referenced strictly to **`GND_ISO`**): must be **`12.0 V ± 5%` (`11.4–12.6 V`)**.
   - Measure `V12_ISO` AC ripple (20 MHz BW): `< 150 mVpp`.
3. **`U6` SOT-223 Thermal Soak Across Full Line Range (`5 V → 12 V → 24 V`):**
   - Step `VIN` from **`5.0 V → 12.0 V → 24.0 V`** (`I_lim = 150 mA`), holding `5 min` at each voltage while monitoring `U6` SOT-223 Tab Pin 2 temperature with an IR camera or thermocouple:
     - `VIN = 5.0 V`: `V3V3_PRI = 3.30 V ± 2%`, `P_U6 ≈ 0.11–0.17 W`, `T_tab ≈ 30–38 °C`.
     - `VIN = 12.0 V`: `V3V3_PRI = 3.30 V ± 2%`, `P_U6 ≈ 0.55–0.85 W`, `T_tab ≈ 48–65 °C`.
     - `VIN = 24.0 V`: `V3V3_PRI = 3.30 V ± 2%`, `P_U6 ≈ 1.3 W` max, **`T_tab ≤ 95 °C`** (confirms `≥ 250 mm²` 2 oz thermal GND pour + thermal vias are effective; abort if `T_tab > 105 °C`).
4. **`U1` (`LT3757A`) Housekeeping, `100 kHz` Clock & UVLO Verification:**
   - Measure `INTVCC` (`U1` Pin 8 / `C5`):
     - At `VIN = 5.0 V`: `~4.6–4.9 V` (LDO dropout tracking `VIN`).
     - At `VIN = 12.0 V` and `24.0 V`: **`7.20 V ± 3%` (`6.98–7.42 V`)**.
   - Measure `FBX` (`U1` Pin 2, `R3 = 62 kΩ` / `R4 = 10 kΩ`): `≈ 0.139 × INTVCC` (`~1.00 V` at `INTVCC = 7.2 V`, safely below `1.60 V` internal error-amp trip so external `VC` loop has full authority).
   - Measure `VC` (`U1` Pin 1, with `PC817` OFF): confirms `R22 (47 kΩ)` / `R23 (15 kΩ)` linearizer holds `VC` active (`~1.5–1.8 V`).
   - Probe `GATE` (`U1` Pin 7) with `10×` scope probe referenced to Primary `GND`: confirm clean **`100 kHz ± 5%` (`95–105 kHz`)** switching pulses (`R2 = 100 kΩ` on `RT` Pin 4), `0 V` to `INTVCC` amplitude, clean rise/fall edges (`< 50 ns`).
   - **SHDN/UVLO Threshold Check (`U1` Pin 9):** Slowly dial `VIN` down from `5.0 V` toward `0 V` (or apply a bench voltage through `1 kΩ` to `SHDN_UVLO` while monitoring `GATE`): confirm switching ceases cleanly when `V(SHDN_UVLO)` drops below **`1.22 V ± 0.05 V`** (`~1.18–1.26 V`) and resumes cleanly above `1.26 V`.

---

### Stage 2 — Secondary Analog Control, Setpoint Dial, LEDs & `1000:1` Monitor (Zero HV Present)

**Configuration:** `T1` still unpopulated. Power `VIN = 12.0 V` (`I_lim = 150 mA`) so `U5` generates `V12_ISO = 12.0 V`. All probes in Stage 2 are referenced **exclusively to `GND_ISO`** (use an isolated bench supply or floating DMM to inject a `0–3.0 V` simulated feedback signal into `V_FB_ISO` through a **`10 kΩ`** protection resistor).

1. **`U7` (`TL431`) Precision Reference & `RV1` 10-Turn Dial Sweep:**
   - Measure `VREF_2V5` (`U7` Cathode / `C23`): must be **`2.495 V ± 0.5%` (`2.483–2.507 V`)**; verify cathode bias current across `R25 (4.7 kΩ)` is `~2.0 mA`.
   - Sweep `RV1` (`10 kΩ` 10-turn pot, with `R26 = 10 kΩ 0.1%` bottom stop) full CCW → full CW while measuring `VREF_ISO` (`U3` Pin 3):
     - **0.0 turns (CCW stop):** **`1.250 V ± 1%`** (`500 V` HV setpoint)
     - **5.0 turns (mid-scale):** **`1.875 V ± 1%`** (`750 V` HV setpoint)
     - **10.0 turns (CW stop):** **`2.500 V ± 1%`** (`1000 V` HV setpoint, `0.125 V/turn = 50 V/turn`)
2. **`U3` (`OP07` PI Error Amp) + `U2` (`PC817`) Closed-Loop Polarity Verification:**
   - Set `RV1` to mid-scale (`VREF_ISO = 1.875 V`).
   - Inject `V_FB_ISO = 1.50 V` (`< VREF_ISO`, simulating HV *too low*):
     - Confirm `OP07_OUT` (`U3` Pin 6) rails **HIGH (`≥ 10.2 V`)** → `PC817` LED OFF (`V_R20 < 0.1 V`) → Primary `VC` (`U1` Pin 1) stays **HIGH** (calling for maximum PWM duty).
   - Raise injected `V_FB_ISO` smoothly past `1.875 V` to `2.10 V` (`> VREF_ISO`, simulating HV *too high*):
     - Confirm `OP07_OUT` swings cleanly **LOW (`≤ 1.8 V`)** → `PC817` LED turns **ON** (`V_R20 ≈ 8–9 V`, `I_LED ≈ 0.55–0.65 mA`) → Primary `VC` (`U1` Pin 1) pulls **LOW (`< 0.8 V`)** and `U1` `GATE` pulses shrink/stop!
   - **CRITICAL:** If `VC` moves in the wrong direction when `V_FB_ISO` exceeds `VREF_ISO`, **DO NOT PROCEED TO STAGE 3** — inspect `U3` Pin 2/3 and `U2` Pin 1–4 wiring.
3. **`U4` (`LM339` Quad Comparator) 3-LED Thresholds & Secondary OVP Override:**
   - Verify divider reference voltages before sweeping `V_FB_ISO`:
     - `V_TH_50V` (`R31 = 190–191 kΩ`, `R32 = 10 kΩ` from `VREF_2V5`): **`0.124–0.125 V`** (`50 V` HV equivalent).
     - `V_TH_RDY` (`R33 = 11.8 kΩ`, `R34 = 10 kΩ` from `VREF_2V5`): **`1.147 V ± 2%`** (`459 V` HV equivalent).
     - `VOVP_2V7_ISO` (`R27 = 34.8 kΩ`, `R28 = 10 kΩ` from `V12_ISO`): **`2.68 V ± 3%` (`2.60–2.76 V`)** (`~1071–1080 V` HV equivalent).
   - Sweep injected `V_FB_ISO` monotonically from `0.00 V → 2.90 V` and log exact LED turn-on points:
     - **`D14` (Amber — HV > 50 V Warning, `U4B`):** OFF below `0.11 V`, turns **ON** cleanly at **`V_FB_ISO = 0.125 V ± 10 mV`** (`~50 V` HV).
     - **`D15` (Green — HV Ready, `U4C`):** OFF below `1.10 V`, turns **ON** cleanly at **`V_FB_ISO = 1.15 V ± 25 mV`** (`~459 V` HV).
     - **`D16` (Red — OVP Trip, `U4D`) & `U4A` Override:** OFF below `2.60 V`, turns **ON** cleanly at **`V_FB_ISO = 2.68–2.70 V`** (`~1071–1080 V` HV), simultaneously clamping `PC817` cathode LOW (forcing `U1` `VC` LOW regardless of `U3` output).
4. **`U8` (`OP07` Unity-Gain Buffer) & `J3` (`1000:1` Scope Monitor) Offset & Linearity Check:**
   - With `V_FB_ISO = 0.00 V` (grounded to `GND_ISO`): check `J3` (`V_MON_1V_KV`).  
     *Bench Note:* Because `U8` (`OP07`) is powered from single-supply `0 V / +12 V`, its output stage typically floors at `~0.8–1.2 V` when `V_FB_ISO = 0 V` (`J3 ≈ 0.32–0.48 V`), and enters linear tracking once `V_FB_ISO ≥ 1.0 V` (`≥ 400 V` HV). Verify exact `0.4000×` (`R29 = 15 kΩ 0.1%`, `R30 = 10 kΩ 0.1%`) linear tracking inside the operating window:
     - Inject `V_FB_ISO = 1.250 V` (`500 V` eq.) → `J3` must read **`0.500 V ± 2 mV`** (offset error `< ±2 mV`, equivalent to `< ±2 V` at HV).
     - Inject `V_FB_ISO = 2.500 V` (`1000 V` eq.) → `J3` must read **`1.000 V ± 2 mV`**.
     - *(Optional M3 upgrade: swap `U8` to a rail-to-rail DIP-8/SOIC-8 precision op-amp such as `OPA192` or `LT1013` if linear `0–400 V` low-end tracking down to `0.000 V` is required.)*
   - Remove the test injection lead from `V_FB_ISO`, power off, and verify `R14–R18` feedback path is intact.

---

### Stage 3 — First HV Ramp, Regulation, Ripple & Load-Step Characterization

**Configuration:**
1. Solder qualified **`T1`** into the PCB (clean flux again with IPA + dry thoroughly!).
2. Connect the **`1.00 MΩ / 5 W` HV dummy load** securely across **`J2`** (`Pin 2 = VOUT_HV`, `Pin 1 = GND_ISO`).
3. Connect the **`1000:1` HV probe** (clipped permanently to `J2` before power-on) and an oscilloscope (AC-coupled `20 MHz` BW for ripple + DC channel on **`J3`** `1000:1` monitor, both referenced to `GND_ISO`).
4. Turn **`RV1` fully CCW (`0.0 turns` → `500 V` minimum setpoint)**.
5. Install the **clear acrylic safety cover** over the PCB.
6. Set Primary bench PSU current limit **`I_lim = 0.60 A`** for `5 V` initial bring-up (`0.35 A` at `12 V`, `0.25 A` at `24 V` — ample for `1 W` output + `~0.4 W` housekeeping while capping fault energy!).

#### Step 3A — Initial Ramp at `500 V` Setpoint (`5 V → 12 V → 24 V`)

1. Enable bench PSU at **`VIN = 5.0 V`** (`I_lim = 0.60 A`, `RV1 = 0.0 turns`):
   - Confirm **`D14` (Amber)** and **`D15` (Green)** illuminate; **`D16` (Red OVP)** stays OFF.
   - Verify `J3` reads **`0.492–0.505 V`** (`500 V ± 2%`; `v5.cir` T3 predicts `491.51 V`) and the `1000:1` HV probe agrees within `±1%`.
   - Measure steady-state output ripple (AC-coupled `20 MHz` BW across `1000:1` HV probe / HV AC-coupling cap): compare against **`T3` target `6.62 mVpp`** (`< 500 mVpp` spec ceiling).
   - Check Primary MOSFET drain peak `Vds_Max` (`Q1` Drain, `10×` probe on Primary `GND` **only** via isolated scope channel or differential probe): verify **`≤ 65 V`** (`T3` sim: `57.23 V`, `> 85 V` margin on `150 V` MOSFET).
2. Raise `VIN` to **`12.0 V`** (`I_lim = 0.35 A`) and **`24.0 V`** (`I_lim = 0.25 A`) at `500 V` setpoint:
   - Verify line regulation (`VOUT_HV` remains `492–505 V`; `T4` sim: `491.97 V`).
   - Measure `24 V → 500 V` worst-case minimum-duty ripple: compare against **`T4` target `147.43 mVpp`** (`< 500 mVpp` ceiling).
   - Verify `Q1` `Vds_Max ≤ 105 V` (`T4` sim: `90.90 V`, `~59 V` margin on `150 V` MOSFET) and `U6` tab temp `≤ 95 °C`.

#### Step 3B — Full `500 V → 1000 V` Sweep & Corner Ripple Verification (`T1` & `T2`)

1. At `VIN = 12.0 V` (`I_lim = 0.45 A`), slowly turn **`RV1` clockwise** using a **non-conductive ceramic/plastic screwdriver** through the safety-cover slot from `0.0 → 5.0 → 10.0 turns`:
   - Confirm smooth, monotonic tracking on `J3`: **`0.500 V → 0.750 V → 1.000 V`** (`500 V → 750 V → 1000 V`, `50 V/turn`) with zero oscillation or audible transformer whine.
2. Verify **`T1` (`5.0 V → 1000 V`, `1.0 mA`, `I_lim = 0.80 A`)**:
   - `VOUT_HV`: **`991–1005 V`** (`T1` sim: `991.32 V`, `Err ≤ 1%`).
   - Ripple: compare against **`T1` target `37.11 mVpp`** (`< 500 mVpp` ceiling).
   - `Q1` `Vds_Max`: **`≤ 65 V`** (`T1` sim: `57.14 V`).
   - Note: `v5.cir` uses a 2-stage post-filter (`2 × 2.2 kΩ / 22 nF`, `-59.3 dB` @ `100 kHz`); if the prototype has only Stage 1 (`R11 = 2.2 kΩ`, `C17 = 22 nF`) populated, ripple will be higher than `v5.cir` — add the second `2.2 kΩ / 22 nF (2 kV)` stage if required to match `< 150 mVpp`.
3. Verify **`T2` (`24.0 V → 1000 V`, `1.0 mA`, `I_lim = 0.30 A`)**:
   - `VOUT_HV`: **`991–1005 V`** (`T2` sim: `991.56 V`).
   - Ripple: compare against **`T2` target `94.83 mVpp`** (`< 500 mVpp` ceiling).
   - `Q1` `Vds_Max`: **`≤ 105 V`** (`T2` sim: `90.57 V`).

#### Step 3C — Dynamic Load-Step Verification (`T7`: `0.2 mA ↔ 1.0 mA` at `12 V → 1000 V`)

1. Set `VIN = 12.0 V`, `VOUT_HV = 1000 V`.
2. Connect a **`5.0 MΩ / 2 W`** HV baseline load (`0.2 mA`) in parallel with a **`1.25 MΩ / 5 W`** HV load switched via an insulated high-voltage reed relay (`≥ 2 kV` contact rating, driven by a `10–20 Hz` square wave on the relay coil).
3. Capture `VOUT_HV` (AC-coupled) on oscilloscope during both `0.2 → 1.0 mA` and `1.0 → 0.2 mA` transitions:
   - Compare against **`T7` (`v5.cir`) targets**:
     - Load-step droop (`0.2 → 1.0 mA`): **`≤ 15 V`** (`T7` sim: **`10.10 V`**)
     - Load-release overshoot (`1.0 → 0.2 mA`): **`≤ 15 V`** (`T7` sim: **`10.24 V`**)
     - Clean, well-damped recovery (zero sustained ringing or OVP nuisance trip).

---

## 3. Fault, OVP & Safe Bleed-Down Verification

### 3.1 Controlled Primary Auxiliary OVP Fault Test (`T6` — Opto-Open Fault)

**Objective:** Verify that if the secondary regulation loop (`U3` / `U2` PC817) fails completely open, the independent 8-turn Primary Auxiliary winding (`T1` pins `4–5`, peak-to-peak rectifier `C25/D12/D2/C8/R24/R8`, `6.8 V` Zener `D3`, and `Q2` `2N7002`) trips `LT3757A` `SHDN/UVLO` below `1.0 V` and safely clamps HV below `1400 V` (well inside the `2000 V` capacitor rating).

**Procedure:**
1. Power OFF, discharge HV completely (Section 3.2), and verify `< 5 V`.
2. Configure `VIN = 12.0 V`, `I_lim = 0.40 A`, `1.00 MΩ / 5 W` dummy load connected, safety cover installed.
3. Attach single-shot oscilloscope trigger on:
   - Ch 1 (Primary-referenced): `U1` Pin 9 **`SHDN_UVLO`** (falling trigger at `1.15 V`).
   - Ch 2 (Primary-referenced): **`AUX_OVP_DC`** (`C8+`).
   - Ch 3 (Secondary `1000:1` HV probe): **`VOUT_HV`**.
4. Simulate an **opto-open fault** by lifting `R20` (`15 kΩ` PC817 LED resistor) or temporarily placing an insulated jumper across `PC817` LED pins `1–2` (forces `I_LED = 0`, removing primary `VC` feedback).
5. Enable `VIN = 12.0 V` briefly (`≤ 1 s`, or single-shot pulse) and capture the fault transient, then immediately disable `VIN`:
   - **Pass Criteria (grounded in `T6` `v5.cir`):**
     - `AUX_OVP_DC` rises to Zener + `Q2` threshold (`~6.8–7.8 V`), turning ON `Q2` (`2N7002`).
     - `SHDN_UVLO` pulls **below `1.0 V`** (`T6` sim: **`0.92 V`**), halting PWM in hiccup/clamped protection.
     - Peak `VOUT_HV` is safely clamped **`< 1400 V`** (`T6` sim: **`1370.9 V` peak**, `1363.05 V` mean) with zero capacitor/diode distress (`C9–C17` rated `2000 V`).
     - `Q1` `Vds_Max` stays **`≤ 100 V`** (`T6` sim: `67.39 V`).
6. Restore `R20` / remove the fault jumper, power cycle, and confirm normal `1000 V` closed-loop regulation recovers cleanly.

### 3.2 Power-Off Bleed-Down & Safe-to-Touch Verification

**Analytical Bleed-Down Parameters (`R12 + R13 = 50 MΩ` || `R14–R18 = 100.25 MΩ` → `R_eff = 33.36 MΩ`):**

| Hardware Configuration | Effective HV Capacitance (`C_eff`) | Stored Energy @ `1 kV` | Open-Circuit `τ = R_eff · C_eff` | Time `1000 V → 50 V` (`3.0 τ`) | Single-Fault Bleeder-Only (`50 MΩ`) `→ 50 V` | With `1 MΩ` Load `→ 50 V` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **KiCad `v1.2` (1-stage `C17 = 22 nF` + CW `~5 nF`)** | `~27 nF` | `13.5 mJ` | **`0.90 s`** | **`2.70 s`** | `4.04 s` | `81 ms` |
| **`v5.cir` (2-stage `44 nF` + CW `~5 nF`)** | `~49 nF` | `24.5 mJ` | **`1.63 s`** | **`4.90 s`** | `7.34 s` | `147 ms` |
| **Worst-Case (`+20%` cap tol on `49 nF`)** | `58.8 nF` | `29.4 mJ` | **`1.96 s`** | **`5.88 s`** | `8.81 s` | `176 ms` |

> **CRITICAL SAFETY NOTE ON AMBER LED `D14`:** When `VIN` is switched OFF, `U6` (`3.3 V`) and `U5` (`V12_ISO`) collapse within `~10–50 ms` — **much faster than the `2.7–8.8 s` open-circuit HV decay**. Therefore, `D14` going dark after removing `VIN` does **not** prove `VOUT_HV < 50 V`!

**Two-Part Bleed-Down Bench Test:**
1. **Live-Indicator Bleed Verification (keeping `V12_ISO` powered):**
   - Disconnect the external `1 MΩ` dummy load (worst-case **open-circuit** output) with the `1000:1` HV probe attached and `VOUT_HV = 1000 V`.
   - Pull `U1` Pin 9 (`SHDN_UVLO`) to Primary `GND` (stopping PWM while keeping `VIN = 12 V` and `V12_ISO = 12 V` alive!).
   - Record the oscilloscope decay curve of `VOUT_HV` from `1000 V → 50 V` and visually confirm **`D14` (Amber LED) extinguishes precisely at `VOUT_HV ≈ 50 V ± 5 V`**.
   - Confirm measured `t(1000 V → 50 V)` matches **`2.2–6.0 s`** (`τ ≈ 0.9–1.9 s`) and `VOUT_HV` reaches **`< 10 V`** within `10 s`.
2. **Mandatory Safe-to-Touch Shutdown Protocol (Every Bench Run):**
   - **Step 1:** Turn bench PSU output **OFF** (`VIN = 0 V`).
   - **Step 2:** Wait **`≥ 15 seconds`** (provides `> 7.5 τ` even under worst-case `+20%` capacitance and single-fault open divider).
   - **Step 3:** Confirm **`< 5 V DC`** on the `1000:1` HV probe.
   - **Step 4:** Touch the **`1 MΩ / 5 W` HV discharge wand** (clipped to `J2.1 GND_ISO`) to `J2.2 (VOUT_HV)`, `C17+`, and `C16+` for **`≥ 2 seconds` each** before removing the acrylic cover or handling the board.

---

## 4. Printable M3 Bench Bring-Up & Sign-Off Log

**Unit Serial / PCB Rev:** `IGCAR-HV-v1.2-___` | **Date:** `____-__-__` | **Operator:** `______________` | **Guide / Safety Witness:** `______________`

| Test ID | Stage | Parameter / Check | Expected Spec (`v5.cir` / `v1.2` / `EFD20`) | Measured Value | Pass / Fail | Initials |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: |
| **P-01** | Pre-Pwr | IPA flux clean & `≥ 6.0 mm` isolation barrier + `3.0 mm` slots visual audit | Zero flux bridges, solder balls, or copper debris | | `[ ] P / [ ] F` | |
| **P-02** | Pre-Pwr | Polarity audit (`T1`, `U2` 180°, `U5`, `C1`, `D1`, `D4–D11`, `U7`, LEDs) | 100% match to `v1.2` schematic & floorplan | | `[ ] P / [ ] F` | |
| **P-03** | Pre-Pwr | Cold Pri–Sec Insulation Resistance (`GND` ↔ `GND_ISO`, `1000 V DC`) | `≥ 100 MΩ` | | `[ ] P / [ ] F` | |
| **M-01** | `T1` | Primary Inductance `L_p` (`100 kHz`, `0.1 Vrms`, Pins `1–2`) | `33.0 µH ± 10%` (`29.7–36.3 µH`) | | `[ ] P / [ ] F` | |
| **M-02** | `T1` | Secondary / Aux Inductance (`L_s` Pins `10–6`, `L_aux` Pins `4–5`) | `L_s = 3.30 mH ± 10%`, `L_aux = 21.1 µH ± 12%` | | `[ ] P / [ ] F` | |
| **M-03** | `T1` | Primary Leakage `L_lk` (Sec shorted) & Winding DCRs | `L_lk ≤ 0.85 µH`; `DCR_p ≤ 60 mΩ`; `DCR_s ≤ 3.5 Ω` | | `[ ] P / [ ] F` | |
| **M-04** | `T1` | Turns Ratio & Dot Phasing (`1.00 Vrms`, `100 kHz` on `1–2`) | `10.0 Vrms ± 3%` (`0°`), `0.80 Vrms ± 5%` (`0°`) | | `[ ] P / [ ] F` | |
| **M-05** | `T1` | Hi-Pot Dielectric Withstand (`Pri+Aux` vs `Sec`, `3.0 kVrms`, `60 s`) | Leakage `< 0.5 mA`, zero arcing | | `[ ] P / [ ] F` | |
| **S1-01** | Stage 1 | `U6` (`MCP1792`) `V3V3_PRI` at `VIN = 5 V / 12 V / 24 V` | `3.30 V ± 2%` (`3.23–3.37 V`) | | `[ ] P / [ ] F` | |
| **S1-02** | Stage 1 | `U6` SOT-223 Tab Temp after 5 min soak at `VIN = 24 V` | `T_tab ≤ 95 °C` (`~1.3 W` on `≥ 250 mm²` pour) | | `[ ] P / [ ] F` | |
| **S1-03** | Stage 1 | `U5` (`B0312S-1WR3`) `V12_ISO` (ref `GND_ISO`) | `12.0 V ± 5%` (`11.4–12.6 V`), rip `< 150 mVpp` | | `[ ] P / [ ] F` | |
| **S1-04** | Stage 1 | `U1` (`LT3757A`) `INTVCC` (`12/24 V`), `GATE` Freq (`RT=100k`), `UVLO` | `7.20 V ± 3%`, `100 kHz ± 5%`, `UVLO = 1.22 V ± 0.05 V` | | `[ ] P / [ ] F` | |
| **S2-01** | Stage 2 | `U7` (`TL431`) `VREF_2V5` & `RV1` 10-Turn Sweep (`VREF_ISO`) | `2.495 V ± 0.5%`; `RV1 = 1.250 → 2.500 V` | | `[ ] P / [ ] F` | |
| **S2-02** | Stage 2 | `U3` (`OP07`) + `U2` (`PC817`) Inverting Loop Polarity | `V_FB > VREF` → `OP07_OUT LOW`, `VC < 0.8 V` | | `[ ] P / [ ] F` | |
| **S2-03** | Stage 2 | `U4` (`LM339`) 3-LED Thresholds (`D14` Amb / `D15` Grn / `D16` Red) | `0.125 V` (`50 V`) / `1.15 V` (`459 V`) / `2.68 V` (`~1071 V`) | | `[ ] P / [ ] F` | |
| **S2-04** | Stage 2 | `U8` (`OP07`) + `J3` `1000:1` Monitor Accuracy (`1.25 V` & `2.50 V` in) | `J3 = 0.500 V ± 2 mV` & `1.000 V ± 2 mV` | | `[ ] P / [ ] F` | |
| **S3-01** | Stage 3 | **`T3` Corner:** `5 V → 500 V` (`1 MΩ` load) Vout / Ripple / `Vds_Max` | `491.5 V` (`±2%`) / `6.62 mVpp` (`<500`) / `≤ 65 V` (`57.2 V`) | | `[ ] P / [ ] F` | |
| **S3-02** | Stage 3 | **`T4` Corner:** `24 V → 500 V` (`1 MΩ` load) Vout / Ripple / `Vds_Max` | `492.0 V` (`±2%`) / `147.4 mVpp` (`<500`) / `≤ 105 V` (`90.9 V`) | | `[ ] P / [ ] F` | |
| **S3-03** | Stage 3 | **`T1` Corner:** `5 V → 1000 V` (`1 MΩ` load) Vout / Ripple / `Vds_Max` | `991.3 V` (`±1%`) / `37.1 mVpp` (`<500`) / `≤ 65 V` (`57.1 V`) | | `[ ] P / [ ] F` | |
| **S3-04** | Stage 3 | **`T2` Corner:** `24 V → 1000 V` (`1 MΩ` load) Vout / Ripple / `Vds_Max` | `991.6 V` (`±1%`) / `94.8 mVpp` (`<500`) / `≤ 105 V` (`90.6 V`) | | `[ ] P / [ ] F` | |
| **S3-05** | Stage 3 | **`T5` Nominal:** `12 V → 1000 V` (`1 MΩ` load) Vout / Ripple / `J3` | `992.4 V` / `27.6 mVpp` / `J3 = 1.000 V ± 1%` | | `[ ] P / [ ] F` | |
| **S3-06** | Stage 3 | **`T7` Load Step:** `12 V → 1000 V`, `0.2 ↔ 1.0 mA` Droop / Overshoot | Droop `≤ 15 V` (`10.1 V` sim) / Ovr `≤ 15 V` (`10.2 V` sim) | | `[ ] P / [ ] F` | |
| **F-01** | Fault | **`T6` Primary Aux OVP:** Opto-open at `12 V` (`SHDN_min` / `HV_peak`) | `SHDN_UVLO < 1.0 V` (`0.92 V`), `HV_peak < 1400 V` (`1371 V`) | | `[ ] P / [ ] F` | |
| **F-02** | Safety | Open-Circuit Bleed-Down (`1000 V → 50 V`, `D14` Amber OFF, PWM off) | `t(1kV→50V) = 2.7–6.0 s`, `D14` OFF at `~50 V`, `< 10 V` by `10 s` | | `[ ] P / [ ] F` | |
| **F-03** | Safety | Discharge Wand Verification (`1 MΩ / 5 W` after `15 s` power-off) | Final residual `VOUT_HV < 1.0 V DC` before handling | | `[ ] P / [ ] F` | |

---

**Final M3 Hardware Release Approval:**

- **Test Engineer Signature & Date:** `____________________________________`
- **IGCAR Engineering Guide Approval & Date:** `___________________________`

#!/usr/bin/env python3
"""
IGCAR Analog HV DC-DC Power Supply (5-24 V -> 500-1000 V, 1 mA)
Analytical Design Verification Script (Phase 2C)

Covers:
  1. 4-Corner DCM Flyback Operating Points (5V/24V x 500V/1000V)
  2. EFD20/10/7 (TDK/EPCOS N87) Core, Air Gap (l_g), B_max, Wire AWG & Window Fill
  3. 4-Stage Cockcroft-Walton Voltage Droop, Ripple & 2-Stage Post-Filter Attenuation
  4. RCD Clamp Snubber Energy, Power Loss & Voltage Stress
  5. Feedback Divider, TL431 Dial, 1000:1 Scope Monitor & Dual-OVP Setpoints
"""

import math
from dataclasses import dataclass

# =============================================================================
# 1. SYSTEM & MAGNETICS CONSTANTS (LOCKED TO v5.cir & KiCad v1.2)
# =============================================================================
F_SW = 100e3          # Switching frequency [Hz] (R_T = 100 kOhm)
T_SW = 1.0 / F_SW     # Switching period [s]
L_PRI = 33e-6         # Primary magnetizing inductance [H]
N_PRI = 10            # Primary turns
N_SEC = 100           # Secondary turns (Np:Ns = 1:10)
N_AUX = 8             # Auxiliary OVP turns (Np:Naux = 10:8)
K_COUP = 0.985        # Magnetic coupling coefficient
L_LK = (1.0 - K_COUP) * L_PRI  # Primary leakage inductance [H]
ETA_EST = 0.72        # Conservative total stage efficiency (flyback + CW + bleeder)
R_SENSE = 0.056       # Current sense resistor [Ohm]
V_SENSE_LIM = 0.100   # LT3757A current-limit threshold [V]

# TDK/EPCOS EFD20/10/7 N87 Ferrite Core Parameters
MU_0 = 4.0 * math.pi * 1e-7
AE_MM2 = 31.0         # Effective magnetic cross-section [mm^2]
AE = AE_MM2 * 1e-6    # [m^2]
LE_MM = 47.0          # Effective magnetic path length [mm]
LE = LE_MM * 1e-3     # [m]
VE_MM3 = 1460.0       # Effective core volume [mm^3]
MU_E_UNGAPPED = 1600  # N87 initial/effective relative permeability (ungapped)
B_SAT_100C = 0.390    # N87 saturation flux density at 100 C [T]
AW_BOBBIN_MM2 = 22.0  # EFD20 8-pin bobbin usable winding window [mm^2]

# Cockcroft-Walton 4-Stage Multiplier & 2-Stage Post-Filter
N_CW = 4
C_CW = 10e-9          # 10 nF / 2 kV ceramic disc per stage
R_POST1 = 2.2e3
C_OUT1 = 22e-9
R_POST2 = 2.2e3
C_OUT2 = 22e-9
R_BLEED = 50e6        # 2 x 25 MOhm series
R_DIV_TOP = 100e6     # 4 x 25 MOhm series
R_DIV_BOT = 250.63e3

# RCD Snubber
R_SNUB = 2.2e3
C_SNUB = 4.7e-9


@dataclass
class CornerResult:
    name: str
    vin: float
    vout: float
    iload: float
    pout_tot: float
    pin: float
    ipk: float
    d_on: float
    d_off: float
    d_tot: float
    dcm_ok: bool
    vreflected: float
    vds_ideal: float
    irms_pri: float
    irms_sec: float


def calc_4_corners() -> list[CornerResult]:
    corners = [
        ("C1: 5V -> 1000V (Max Duty)",   5.0,  1000.0, 1.0e-3),
        ("C2: 24V -> 1000V (Max Stress)", 24.0, 1000.0, 1.0e-3),
        ("C3: 5V -> 500V (Min Out)",     5.0,   500.0, 1.0e-3),
        ("C4: 24V -> 500V (Min Duty)",   24.0,  500.0, 1.0e-3),
    ]
    results = []
    for name, vin, vout, iload in corners:
        # Total HV load including 50M bleeder + 100M divider
        i_bleed = vout / R_BLEED
        i_div = vout / R_DIV_TOP
        pout_tot = vout * (iload + i_bleed + i_div)
        pin = pout_tot / ETA_EST

        # DCM flyback: Pin = 0.5 * L_pri * I_pk^2 * f_sw
        ipk = math.sqrt(2.0 * pin / (L_PRI * F_SW))
        t_on = L_PRI * ipk / vin
        d_on = t_on * F_SW

        # Reflected secondary flyback voltage on primary:
        # In a 4-stage CW flyback, the first multiplier stage clamps the positive flyback
        # pulse at >= Vout / (2*N_cw) (~125 V at 1000 V, ~62.5 V at 500 V).
        v_sec_pp = (vout / N_CW) + 8.0 * 0.8 + 15.0
        v_sec_pos = max(v_sec_pp - (N_SEC / N_PRI) * vin, vout / (2.0 * N_CW))
        v_refl = v_sec_pos * (N_PRI / N_SEC)

        t_off = L_PRI * ipk / v_refl
        d_off = t_off * F_SW
        d_tot = d_on + d_off

        # Triangular DCM RMS currents
        irms_pri = ipk * math.sqrt(d_on / 3.0)
        ipk_sec = ipk * (N_PRI / N_SEC)
        irms_sec = ipk_sec * math.sqrt(d_off / 3.0)

        # Ideal Vds (without leakage spike; RCD snubber adds ~20-35 V)
        vds_ideal = vin + v_refl

        results.append(CornerResult(
            name=name, vin=vin, vout=vout, iload=iload,
            pout_tot=pout_tot, pin=pin, ipk=ipk,
            d_on=d_on, d_off=d_off, d_tot=d_tot, dcm_ok=(d_tot < 0.90),
            vreflected=v_refl, vds_ideal=vds_ideal,
            irms_pri=irms_pri, irms_sec=irms_sec,
        ))
    return results


def calc_magnetics(corners: list[CornerResult]) -> dict:
    # Required AL value
    al_nh = (L_PRI / (N_PRI ** 2)) * 1e9  # nH / turn^2

    # Reluctance: R_total = N^2 / L = l_e/(mu0*mu_r*Ae) + l_g/(mu0*Ae)
    r_tot = (N_PRI ** 2) / L_PRI
    r_core = LE / (MU_0 * MU_E_UNGAPPED * AE)
    r_gap = r_tot - r_core
    lg_m = r_gap * MU_0 * AE
    lg_mm = lg_m * 1e3

    # Peak flux density B_max = (L * I_pk) / (N * A_e)
    ipk_ss_max = max(c.ipk for c in corners)
    b_max_ss = (L_PRI * ipk_ss_max) / (N_PRI * AE)
    i_lim_ic = V_SENSE_LIM / R_SENSE
    b_max_ilim = (L_PRI * i_lim_ic) / (N_PRI * AE)

    # Skin depth in copper at 100 kHz (rho_Cu(75C) ~ 2.1e-8 Ohm*m)
    rho_cu = 2.1e-8
    delta_mm = math.sqrt(rho_cu / (math.pi * F_SW * MU_0)) * 1e3

    # Wire selection:
    # Primary (10 T): 2x parallel AWG 28 (d_bare = 0.321 mm < 2*delta = 0.46 mm, A = 0.162 mm^2)
    # Secondary (100 T): AWG 36 (d_bare = 0.127 mm, d_ins = 0.152 mm, A = 0.0127 mm^2)
    # Aux (8 T): AWG 32 (d_bare = 0.202 mm, d_ins = 0.232 mm, A = 0.0320 mm^2)
    a_pri_mm2 = 2 * (math.pi * (0.321 / 2) ** 2)
    a_sec_mm2 = math.pi * (0.127 / 2) ** 2
    a_aux_mm2 = math.pi * (0.202 / 2) ** 2

    irms_pri_max = max(c.irms_pri for c in corners)
    irms_sec_max = max(c.irms_sec for c in corners)
    j_pri = irms_pri_max / a_pri_mm2
    j_sec = irms_sec_max / a_sec_mm2

    cu_area_tot = N_PRI * a_pri_mm2 + N_SEC * a_sec_mm2 + N_AUX * a_aux_mm2
    ku = cu_area_tot / AW_BOBBIN_MM2

    return {
        "AL_nH_T2": al_nh,
        "lg_mm": lg_mm,
        "ipk_ss_max_A": ipk_ss_max,
        "B_max_ss_mT": b_max_ss * 1e3,
        "I_lim_IC_A": i_lim_ic,
        "B_max_ilim_mT": b_max_ilim * 1e3,
        "B_sat_100C_mT": B_SAT_100C * 1e3,
        "skin_depth_mm": delta_mm,
        "J_pri_A_mm2": j_pri,
        "J_sec_A_mm2": j_sec,
        "Cu_area_mm2": cu_area_tot,
        "Ku_fill": ku,
    }


def calc_cw_and_filter() -> dict:
    i_load = 1.0e-3
    # Classical Cockcroft-Walton formulas (N = 4 stages, full-wave/flyback f_sw = 100 kHz)
    dv_droop = (i_load / (F_SW * C_CW)) * ((2.0 / 3.0) * (N_CW ** 3) + 0.5 * (N_CW ** 2) - (1.0 / 6.0) * N_CW)
    dv_rip_raw = (i_load / (F_SW * C_CW)) * (N_CW * (N_CW + 1) / 2.0)

    # 2-stage RC post-filter (2.2k / 22nF x 2)
    fc_stage = 1.0 / (2.0 * math.pi * R_POST1 * C_OUT1)
    # Transfer magnitude at f_sw for 2 cascaded RC stages (approx for f >> fc)
    atten_1 = 1.0 / math.sqrt(1.0 + (F_SW / fc_stage) ** 2)
    atten_2_db = 20.0 * math.log10(atten_1 ** 2)
    dv_rip_post_mv = dv_rip_raw * (atten_1 ** 2) * 1e3
    v_drop_post = i_load * (R_POST1 + R_POST2)

    return {
        "CW_droop_V": dv_droop,
        "CW_raw_ripple_Vpp": dv_rip_raw,
        "Post_fc_Hz": fc_stage,
        "Post_atten_100kHz_dB": atten_2_db,
        "Post_ripple_100kHz_mVpp": dv_rip_post_mv,
        "Post_DC_drop_1mA_V": v_drop_post,
    }


def calc_snubber(corners: list[CornerResult]) -> dict:
    # Worst-case steady-state and startup snubber dissipation
    ipk_ss = max(c.ipk for c in corners)
    p_lk_ss = 0.5 * L_LK * (ipk_ss ** 2) * F_SW
    # With clamp voltage V_snub ~ 45 V above VIN (at 24V -> Vds_clamp ~ 69V; sim peak 90.9V during startup)
    v_clamp_24v = 45.0
    p_rsnub_24v = (v_clamp_24v ** 2) / R_SNUB
    # Effective snubber power in steady state is bounded by E_lk * f_sw * (V_clamp / (V_clamp - V_refl))
    v_refl_max = max(c.vreflected for c in corners)
    p_snub_eff = p_lk_ss * (v_clamp_24v / max(v_clamp_24v - v_refl_max, 5.0))
    dv_snub_rip = (v_clamp_24v / (R_SNUB * C_SNUB * F_SW))
    return {
        "L_lk_uH": L_LK * 1e6,
        "P_lk_ss_mW": p_lk_ss * 1e3,
        "P_snub_eff_mW": p_snub_eff * 1e3,
        "P_Rsnub_at_45V_W": p_rsnub_24v,
        "V_snub_rip_Vpp": dv_snub_rip,
    }


def main():
    corners = calc_4_corners()
    mag = calc_magnetics(corners)
    cw = calc_cw_and_filter()
    snub = calc_snubber(corners)

    print("=" * 86)
    print("IGCAR ANALOG HV DC-DC POWER SUPPLY (5-24 V -> 500-1000 V, 1 mA) — ANALYTICAL DESIGN")
    print("=" * 86)

    print("\n[1] 4-CORNER DCM FLYBACK OPERATING MATRIX (Lp = 33 uH, f_sw = 100 kHz, 10:100:8)")
    hdr = f"{'Corner':<30} {'Pin(W)':>7} {'Ipk(A)':>7} {'D_on':>6} {'D_off':>6} {'D_tot':>6} {'DCM':>5} {'Vds_id':>7} {'Ipri_rms':>8}"
    print(hdr)
    print("-" * len(hdr))
    for c in corners:
        print(
            f"{c.name:<30} {c.pin:7.2f} {c.ipk:7.3f} {c.d_on:6.3f} {c.d_off:6.3f} "
            f"{c.d_tot:6.3f} {'OK' if c.dcm_ok else 'CCM!':>5} {c.vds_ideal:6.1f}V {c.irms_pri:7.3f}A"
        )

    print("\n[2] EFD20/10/7 (TDK/EPCOS N87) MAGNETICS & WINDING VERIFICATION")
    print(f"  Required AL           : {mag['AL_nH_T2']:.1f} nH/T^2  (Np = {N_PRI} T -> Lp = {L_PRI*1e6:.1f} uH)")
    print(f"  Required Air Gap l_g  : {mag['lg_mm']:.3f} mm  (total center-leg gap)")
    print(f"  Steady-State B_max    : {mag['B_max_ss_mT']:.1f} mT  at Ipk_ss = {mag['ipk_ss_max_A']:.3f} A")
    print(f"  Current-Limit B_max   : {mag['B_max_ilim_mT']:.1f} mT  at I_lim = {mag['I_lim_IC_A']:.2f} A  (B_sat@100C = {mag['B_sat_100C_mT']:.0f} mT -> {(1 - mag['B_max_ilim_mT']/mag['B_sat_100C_mT'])*100:.1f}% margin)")
    print(f"  Cu Skin Depth @100kHz : {mag['skin_depth_mm']:.3f} mm  (2*delta = {2*mag['skin_depth_mm']:.3f} mm)")
    print(f"  Current Density J_pri : {mag['J_pri_A_mm2']:.2f} A/mm^2  (2x AWG 28 parallel)")
    print(f"  Current Density J_sec : {mag['J_sec_A_mm2']:.2f} A/mm^2  (AWG 36 single)")
    print(f"  Total Copper Area     : {mag['Cu_area_mm2']:.2f} mm^2  -> Window Fill Ku = {mag['Ku_fill']*100:.1f}% (ample room for 3kV Kapton insulation)")

    print("\n[3] 4-STAGE COCKCROFT-WALTON MULTIPLIER & 2-STAGE POST-FILTER")
    print(f"  CW Load Droop (1 mA)  : {cw['CW_droop_V']:.2f} V  (N = {N_CW}, C = {C_CW*1e9:.0f} nF, f = {F_SW*1e-3:.0f} kHz)")
    print(f"  CW Raw Switching Rip  : {cw['CW_raw_ripple_Vpp']:.2f} Vpp  (before post-filter)")
    print(f"  2-Stage Post-Filter   : 2 x (2.2 kOhm / 22 nF), fc = {cw['Post_fc_Hz']:.0f} Hz/stage")
    print(f"  100 kHz Attenuation   : {cw['Post_atten_100kHz_dB']:.1f} dB  -> Post-filter 100 kHz ripple ~ {cw['Post_ripple_100kHz_mVpp']:.2f} mVpp")
    print(f"  Post-Filter DC Drop   : {cw['Post_DC_drop_1mA_V']:.2f} V at 1.0 mA (0.44% of 1000 V)")

    print("\n[4] RCD CLAMP SNUBBER (R_snub = 2.2 kOhm, C_snub = 4.7 nF)")
    print(f"  Leakage Inductance    : {snub['L_lk_uH']:.3f} uH  (k = {K_COUP})")
    print(f"  Steady-State E_lk*f   : {snub['P_lk_ss_mW']:.1f} mW  (effective clamp loss ~ {snub['P_snub_eff_mW']:.1f} mW)")
    print(f"  Worst-Case R_snub P   : {snub['P_Rsnub_at_45V_W']:.2f} W at 45 V clamp -> 1 W 1206/2512 rated resistor")
    print(f"  Snubber Cap Ripple    : {snub['V_snub_rip_Vpp']:.1f} Vpp  (250 V C0G/X7R rated)")

    print("\n[5] PRECISION FEEDBACK, DIAL, SCOPE MONITOR & DUAL-OVP SETPOINTS")
    k_div = R_DIV_BOT / (R_DIV_TOP + R_DIV_BOT)
    v_fb_1000 = 1000.0 * k_div
    v_fb_500 = 500.0 * k_div
    v_ovp_ref = 12.0 * 10e3 / (34.8e3 + 10e3)
    v_hv_ovp = v_ovp_ref / k_div
    v_mon_1000 = v_fb_1000 * (10e3 / (15e3 + 10e3))
    print(f"  HV Divider Ratio      : 100 MOhm / 250.63 kOhm -> V_FB = {v_fb_1000:.4f} V @ 1000 V, {v_fb_500:.4f} V @ 500 V")
    print(f"  TL431 + 10-Turn Dial  : VREF_ISO = 1.250..2.500 V (50 V/turn across 500-1000 V)")
    print(f"  1000:1 Scope Monitor  : OP07 Follower + 15k/10k -> {v_mon_1000:.4f} V @ 1000 V (1.000 V/kV)")
    print(f"  Secondary LM339 OVP   : VOVP_REF = {v_ovp_ref:.3f} V -> Trips at {v_hv_ovp:.1f} V (pulls PC817 hard ON)")
    print(f"  Primary Aux OVP (8T)  : Peak-to-peak rectifier + 11k/10k divider -> Trips at ~1371 V in opto-open fault")
    print("=" * 86)


if __name__ == "__main__":
    main()

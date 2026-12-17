#!/usr/bin/env python3
r"""
IGCAR Analog HV DC-DC Power Supply — Automated 7-Test LTspice Validation Suite (v5)
Configured for:
  - LTspice 26: C:\Program Files\ADI\LTspice\LTspice.exe
  - Workspace : E:\igcar-hv-supply\
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import re
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from spicelib import RawRead

# === USER ENVIRONMENT PATHS ===
LTSPICE_EXE = Path(r"C:\Program Files\ADI\LTspice\LTspice.exe")
REPO_ROOT = Path(r"E:\igcar-hv-supply")
BASE_CIR = REPO_ROOT / "02_ltspice" / "IGCAR_HV_LT3757A_1000V_1mA_DCM_v5.cir"
RUN_DIR = REPO_ROOT / "05_reports" / "sim_runs"
PLOT_DIR = REPO_ROOT / "05_reports" / "plots"
SUMMARY_CSV = REPO_ROOT / "05_reports" / "sim_summary.csv"

# === 7-TEST VALIDATION MATRIX ===
TESTS = [
    {
        "name": "T1_5V_1000V_MaxDuty",
        "VIN_VAL": "5.0", "VSET_REF": "2.50", "R_LOAD": "1Meg",
        "CTR_SCALE": "1.0", "FAULT_OPTO_OPEN": "0", "LOAD_STEP": "0",
        "target_vout": 1000.0, "is_fault": False, "is_load_step": False,
    },
    {
        "name": "T2_24V_1000V_MaxStress",
        "VIN_VAL": "24.0", "VSET_REF": "2.50", "R_LOAD": "1Meg",
        "CTR_SCALE": "1.0", "FAULT_OPTO_OPEN": "0", "LOAD_STEP": "0",
        "target_vout": 1000.0, "is_fault": False, "is_load_step": False,
    },
    {
        "name": "T3_5V_500V_MinOut",
        "VIN_VAL": "5.0", "VSET_REF": "1.25", "R_LOAD": "500k",
        "CTR_SCALE": "1.0", "FAULT_OPTO_OPEN": "0", "LOAD_STEP": "0",
        "target_vout": 500.0, "is_fault": False, "is_load_step": False,
    },
    {
        "name": "T4_24V_500V_MinDuty",
        "VIN_VAL": "24.0", "VSET_REF": "1.25", "R_LOAD": "500k",
        "CTR_SCALE": "1.0", "FAULT_OPTO_OPEN": "0", "LOAD_STEP": "0",
        "target_vout": 500.0, "is_fault": False, "is_load_step": False,
    },
    {
        "name": "T5_12V_1000V_MinCTR",
        "VIN_VAL": "12.0", "VSET_REF": "2.50", "R_LOAD": "1Meg",
        "CTR_SCALE": "0.4", "FAULT_OPTO_OPEN": "0", "LOAD_STEP": "0",
        "target_vout": 1000.0, "is_fault": False, "is_load_step": False,
    },
    {
        "name": "T6_12V_Fault_OptoOpen",
        "VIN_VAL": "12.0", "VSET_REF": "2.50", "R_LOAD": "1Meg",
        "CTR_SCALE": "1.0", "FAULT_OPTO_OPEN": "1", "LOAD_STEP": "0",
        "target_vout": None, "is_fault": True, "is_load_step": False,
    },
    {
        "name": "T7_12V_1000V_LoadStep",
        "VIN_VAL": "12.0", "VSET_REF": "2.50", "R_LOAD": "5Meg",
        "CTR_SCALE": "1.0", "FAULT_OPTO_OPEN": "0", "LOAD_STEP": "1",
        "target_vout": 1000.0, "is_fault": False, "is_load_step": True,
    },
]


def get_trace_ci(raw: RawRead, candidate_name: str):
    """Case-insensitive LTspice trace lookup."""
    lookup = {name.lower(): name for name in raw.get_trace_names()}
    key = candidate_name.lower()
    if key not in lookup:
        raise KeyError(f"Trace '{candidate_name}' not found. Available: {raw.get_trace_names()[:15]}")
    return np.asarray(raw.get_trace(lookup[key]).get_wave(), dtype=float)


def patch_cir(base_text: str, cfg: dict) -> str:
    """Replace the two .param directive lines inside the SPICE .cir netlist."""
    p1 = (
        f".param VIN_VAL={cfg['VIN_VAL']} VSET_REF={cfg['VSET_REF']} "
        f"R_LOAD={cfg['R_LOAD']} CTR_SCALE={cfg['CTR_SCALE']}"
    )
    p2 = f".param FAULT_OPTO_OPEN={cfg['FAULT_OPTO_OPEN']} LOAD_STEP={cfg.get('LOAD_STEP', '0')}"
    text = re.sub(r"^\.param\s+VIN_VAL=.*$", p1, base_text, flags=re.MULTILINE)
    text = re.sub(r"^\.param\s+FAULT_OPTO_OPEN=.*$", p2, text, flags=re.MULTILINE)
    return text


def run_ltspice_worker(base_text: str, cfg: dict) -> tuple[dict, int]:
    """Write patched netlist and invoke LTspice in batch mode."""
    name = cfg["name"]
    cir_file = RUN_DIR / f"{name}.cir"
    cir_file.write_text(patch_cir(base_text, cfg), encoding="utf-8")
    print(f"[RUN] {name} ...", flush=True)

    proc = subprocess.run(
        [str(LTSPICE_EXE), "-b", str(cir_file)],
        capture_output=True,
        text=True,
        timeout=300,
    )
    print(f"[DONE] {name} (rc={proc.returncode})", flush=True)
    return cfg, proc.returncode


def analyze_and_plot(cfg: dict, rc: int) -> dict:
    name = cfg["name"]
    raw_file = RUN_DIR / f"{name}.raw"
    log_file = RUN_DIR / f"{name}.log"

    if rc != 0 or not raw_file.exists():
        err_hint = ""
        if log_file.exists():
            err_hint = log_file.read_text(errors="ignore")[-400:]
        return {
            "Test": name,
            "Status": "ERROR",
            "Vout_Mean_V": np.nan,
            "Ripple_mVpp": np.nan,
            "Vds_Max_V": np.nan,
            "Ipri_Peak_A": np.nan,
            "Notes": f"LTspice failed (rc={rc}). {err_hint.strip()}",
        }

    raw = RawRead(str(raw_file))
    t = np.asarray(raw.get_trace("time").get_wave(), dtype=float)
    v_out = get_trace_ci(raw, "V(vout_hv)") - get_trace_ci(raw, "V(gnd_iso)")
    v_sw = get_trace_ci(raw, "V(sw_node)")
    i_pri = get_trace_ci(raw, "I(L_PRI)")
    v_shdn = get_trace_ci(raw, "V(shdn_uvlo)")

    ss_mask = t >= (t[-1] * 0.80)
    vout_mean = float(np.mean(v_out[ss_mask]))
    ripple_mvpp = float((np.max(v_out[ss_mask]) - np.min(v_out[ss_mask])) * 1e3)
    vds_max = float(np.max(v_sw))
    ipri_pk = float(np.max(np.abs(i_pri)))
    vout_peak = float(np.max(v_out))
    shdn_min_late = float(np.min(v_shdn[t >= (t[-1] * 0.25)]))

    if cfg["is_fault"]:
        ovp_tripped = (vout_peak > 200.0) and (shdn_min_late < 1.25) and (vout_peak < 1400.0)
        status = "PASS" if ovp_tripped else "CHECK"
        notes = f"Peak HV={vout_peak:.1f} V, SHDN_min={shdn_min_late:.2f} V"
    elif cfg.get("is_load_step", False):
        target = cfg["target_vout"]
        step_win = (t >= 48e-3) & (t <= 72e-3)
        pre_win = (t >= 44e-3) & (t < 47.8e-3)
        hi_win = (t >= 56e-3) & (t < 63.8e-3)
        post_win = t >= 72e-3
        v_pre = float(np.mean(v_out[pre_win])) if np.any(pre_win) else vout_mean
        v_hi = float(np.mean(v_out[hi_win])) if np.any(hi_win) else vout_mean
        v_post = float(np.mean(v_out[post_win])) if np.any(post_win) else vout_mean
        v_min_step = float(np.min(v_out[step_win]))
        v_max_step = float(np.max(v_out[step_win]))
        droop_v = v_pre - v_min_step
        overshoot_v = v_max_step - v_pre
        err_hi = abs(v_hi - target) / target * 100.0
        err_post = abs(v_post - target) / target * 100.0
        ripple_mvpp = float((np.max(v_out[post_win]) - np.min(v_out[post_win])) * 1e3) if np.any(post_win) else ripple_mvpp
        ok = (err_hi <= 3.0) and (err_post <= 3.0) and (vds_max < 110.0) and (droop_v < 50.0) and (overshoot_v < 50.0)
        status = "PASS" if ok else "CHECK"
        notes = f"0.2<->1.0mA: Droop={droop_v:.2f}V, Ovr={overshoot_v:.2f}V, Hi={v_hi:.1f}V"
    else:
        target = cfg["target_vout"]
        err_pct = abs(vout_mean - target) / target * 100.0
        ok = (err_pct <= 3.0) and (ripple_mvpp <= 500.0) and (vds_max < 110.0) and (ipri_pk > 0.1)
        status = "PASS" if ok else "CHECK"
        notes = f"Err={err_pct:.2f}% vs {target:.0f} V, Rip={ripple_mvpp:.1f} mVpp"

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 5.2), dpi=160, sharex=True)
    ax1.plot(t * 1e3, v_out, color="#0f3d5e", linewidth=1.3, label="V(VOUT_HV, GND_ISO)")
    ax1.set_ylabel("Output Voltage (V)")
    ax1.set_title(f"{name}  |  {status}  ({notes})")
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(loc="best")

    if cfg["is_fault"]:
        ax2.plot(t * 1e3, v_shdn, color="#b91c1c", linewidth=1.3, label="V(SHDN_UVLO)")
        ax2.set_ylabel("SHDN/UVLO (V)")
    elif cfg.get("is_load_step", False):
        i_load = (get_trace_ci(raw, "I(R_LOAD_1M)") + get_trace_ci(raw, "I(B_LOAD_STEP)")) * 1e3
        ax2.plot(t * 1e3, i_load, color="#15803d", linewidth=1.3, label="I_LOAD (mA)")
        ax2.set_ylabel("Load Current (mA)")
    else:
        ax2.plot(t * 1e3, v_sw, color="#c26a0a", linewidth=0.9, label="V(SW_NODE)")
        ax2.set_ylabel("MOSFET Drain Vds (V)")
    ax2.set_xlabel("Time (ms)")
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.legend(loc="best")

    fig.tight_layout()
    fig.savefig(PLOT_DIR / f"{name}.png", dpi=160)
    plt.close(fig)

    return {
        "Test": name,
        "Status": status,
        "Vout_Mean_V": round(vout_mean, 2),
        "Ripple_mVpp": round(ripple_mvpp, 2),
        "Vds_Max_V": round(vds_max, 2),
        "Ipri_Peak_A": round(ipri_pk, 3),
        "Notes": notes,
    }


def main():
    parser = argparse.ArgumentParser(description="Run IGCAR HV LTspice validation suite.")
    parser.add_argument("--only", type=str, default="", help="Comma-separated prefixes, e.g. T1,T2,T6")
    parser.add_argument("--workers", type=int, default=4, help="Parallel LTspice workers")
    args = parser.parse_args()

    if not LTSPICE_EXE.exists():
        print(f"ERROR: LTspice not found at {LTSPICE_EXE}")
        sys.exit(1)
    if not BASE_CIR.exists():
        print(f"ERROR: Netlist not found at {BASE_CIR}")
        sys.exit(1)

    RUN_DIR.mkdir(parents=True, exist_ok=True)
    PLOT_DIR.mkdir(parents=True, exist_ok=True)
    base_text = BASE_CIR.read_text(encoding="utf-8", errors="ignore")

    selected = TESTS
    if args.only:
        prefixes = [p.strip().lower() for p in args.only.split(",") if p.strip()]
        selected = [c for c in TESTS if any(c["name"].lower().startswith(p) for p in prefixes)]

    rc_map = {}
    with ThreadPoolExecutor(max_workers=min(args.workers, len(selected))) as ex:
        futs = {ex.submit(run_ltspice_worker, base_text, cfg): cfg for cfg in selected}
        for fut in as_completed(futs):
            cfg, rc = fut.result()
            rc_map[cfg["name"]] = rc

    results = [analyze_and_plot(cfg, rc_map[cfg["name"]]) for cfg in selected]
    df = pd.DataFrame(results)
    if not args.only:
        df.to_csv(SUMMARY_CSV, index=False)

    print(f"\n=== IGCAR LTspice {len(selected)}-Test Summary (v5 Native Netlist) ===")
    print(df.to_string(index=False))
    if not args.only:
        print(f"\nSaved summary CSV : {SUMMARY_CSV}")
    print(f"Saved waveform PNGs: {PLOT_DIR}")


if __name__ == "__main__":
    main()

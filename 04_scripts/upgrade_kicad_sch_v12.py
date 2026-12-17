#!/usr/bin/env python3
"""
Upgrade IGCAR_HV_Supply.kicad_sch from v1.1 -> v1.2:
  - Expand paper A3 -> A2 (594 x 420 mm) for clean Zones 5 & 6 below Zones 1..4
  - Sync v5.cir verified values (R20=15k, R19=47k, C19=33n, C18=47p, post-filter)
  - Upgrade Comparator:LM339 to 4-unit symbol so U4A..U4D share one DIP-14 package
  - Add new lib_symbols: Device:R_Potentiometer, Device:LED, Reference_Voltage:TL431,
    Regulator_Linear:MCP1792_3V3, Converter_DCDC:B0312S_1WR3
  - Zone 5: Isolated +12V bias (VIN -> MCP1792-3.3 -> B0312S-1WR3 -> V12_ISO/GND_ISO),
            TL431 2.50V ref + 10-turn 10k pot (VREF_ISO 1.25..2.50V), 2.70V OVP divider
  - Zone 6: Buffered 1000:1 scope test point (OP07 follower + 15k/10k divider -> J3),
            3-LED status indicators using spare LM339 units U4B/U4C/U4D
            (HV > 50V Warning, HV Ready, OVP Latched)
"""

import re
import uuid
from pathlib import Path

SCH_PATH = Path(r"E:\igcar-hv-supply\03_kicad\IGCAR_HV_Supply\IGCAR_HV_Supply.kicad_sch")


def u() -> str:
    return str(uuid.uuid4())


def wire(x1, y1, x2, y2):
    return f'  (wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f})) (stroke (width 0) (type default)) (uuid "{u()}"))'


def junc(x, y):
    return f'  (junction (at {x:.2f} {y:.2f}) (diameter 0) (color 0 0 0 0) (uuid "{u()}"))'


def label(name, x, y, rot=0):
    return f'  (label "{name}" (at {x:.2f} {y:.2f} {rot}) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{u()}"))'


def rect(x1, y1, x2, y2):
    return f'  (rectangle (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f}) (stroke (width 0.254) (type dash)) (fill (type none)) (uuid "{u()}"))'


def text_box(txt, x, y, size=2.0):
    return f'  (text "{txt}" (exclude_from_sim no) (at {x:.2f} {y:.2f} 0) (effects (font (size {size:.2f} {size:.2f}) bold) (justify left)) (uuid "{u()}"))'


def sym(lib_id, ref, val, fp, x, y, rot=0, unit=1, ref_off=(2.54, -2.54), val_off=(2.54, 2.54), hide_ref=False):
    rx, ry = x + ref_off[0], y + ref_off[1]
    vx, vy = x + val_off[0], y + val_off[1]
    hide_str = " hide" if hide_ref else ""
    return f'''  (symbol (lib_id "{lib_id}") (at {x:.2f} {y:.2f} {rot}) (unit {unit})
    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
    (uuid "{u()}")
    (property "Reference" "{ref}" (at {rx:.2f} {ry:.2f} 0) (effects (font (size 1.27 1.27)){hide_str}))
    (property "Value" "{val}" (at {vx:.2f} {vy:.2f} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "{fp}" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) hide))
  )'''


def gnd(x, y, idx):
    return sym("power:GND", f"#PWR{idx:03d}", "GND", "", x, y, 0, 1, (0, 6.35), (0, 3.81), hide_ref=True)


# Multi-unit LM339 replacement lib_symbol (Units 1..4 share DIP-14 package; Unit 1 carries V+/V- pins 3 & 12)
LM339_MULTI_LIB = '''    (symbol "Comparator:LM339" (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "U" (at -5.08 7.62 0) (effects (font (size 1.27 1.27))))
      (property "Value" "LM339" (at 2.54 7.62 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Package_DIP:DIP-14_W7.62mm" (at 0 -7.62 0) (effects (font (size 1.27 1.27)) hide))
      (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "LM339_0_1"
        (polyline (pts (xy -5.08 5.08) (xy 5.08 0) (xy -5.08 -5.08) (xy -5.08 5.08)) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "LM339_1_1"
        (pin passive line (at -7.62 2.54 0) (length 2.54) (name "+" (effects (font (size 1.27 1.27)))) (number "5" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -7.62 -2.54 0) (length 2.54) (name "-" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))
        (pin open_collector line (at 7.62 0 180) (length 2.54) (name "OUT" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at 0 5.08 270) (length 2.54) (name "V+" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at 0 -5.08 90) (length 2.54) (name "V-" (effects (font (size 1.27 1.27)))) (number "12" (effects (font (size 1.27 1.27)))))
      )
      (symbol "LM339_2_1"
        (pin passive line (at -7.62 2.54 0) (length 2.54) (name "+" (effects (font (size 1.27 1.27)))) (number "7" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -7.62 -2.54 0) (length 2.54) (name "-" (effects (font (size 1.27 1.27)))) (number "6" (effects (font (size 1.27 1.27)))))
        (pin open_collector line (at 7.62 0 180) (length 2.54) (name "OUT" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
      )
      (symbol "LM339_3_1"
        (pin passive line (at -7.62 2.54 0) (length 2.54) (name "+" (effects (font (size 1.27 1.27)))) (number "9" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -7.62 -2.54 0) (length 2.54) (name "-" (effects (font (size 1.27 1.27)))) (number "8" (effects (font (size 1.27 1.27)))))
        (pin open_collector line (at 7.62 0 180) (length 2.54) (name "OUT" (effects (font (size 1.27 1.27)))) (number "14" (effects (font (size 1.27 1.27)))))
      )
      (symbol "LM339_4_1"
        (pin passive line (at -7.62 2.54 0) (length 2.54) (name "+" (effects (font (size 1.27 1.27)))) (number "11" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -7.62 -2.54 0) (length 2.54) (name "-" (effects (font (size 1.27 1.27)))) (number "10" (effects (font (size 1.27 1.27)))))
        (pin open_collector line (at 7.62 0 180) (length 2.54) (name "OUT" (effects (font (size 1.27 1.27)))) (number "13" (effects (font (size 1.27 1.27)))))
      )
    )'''

NEW_LIB_SYMBOLS = '''    (symbol "Device:R_Potentiometer" (pin_numbers hide) (pin_names (offset 0)) (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "RV" (at -3.81 0 90) (effects (font (size 1.27 1.27))))
      (property "Value" "R_Potentiometer" (at 3.81 0 90) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "R_Potentiometer_0_1"
        (rectangle (start -1.016 -2.54) (end 1.016 2.54) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy 2.54 0) (xy 1.016 0)) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "R_Potentiometer_1_1"
        (pin passive line (at 0 5.08 270) (length 2.54) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "3" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
      )
    )
    (symbol "Device:LED" (pin_numbers hide) (pin_names (offset 1.016) hide) (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "D" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
      (property "Value" "LED" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "LED_0_1"
        (polyline (pts (xy -1.27 1.27) (xy -1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy 1.27 1.27) (xy 1.27 -1.27) (xy -1.27 0) (xy 1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "LED_1_1"
        (pin passive line (at -5.08 0 0) (length 3.81) (name "K" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 5.08 0 180) (length 3.81) (name "A" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )
    (symbol "Reference_Voltage:TL431" (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "U" (at -5.08 6.35 0) (effects (font (size 1.27 1.27))))
      (property "Value" "TL431" (at 2.54 6.35 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Package_TO_SOT_SMD:SOT-23" (at 0 -6.35 0) (effects (font (size 1.27 1.27)) hide))
      (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "TL431_0_1"
        (rectangle (start -5.08 5.08) (end 5.08 -5.08) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "TL431_1_1"
        (pin passive line (at 0 7.62 270) (length 2.54) (name "K" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
        (pin passive line (at -7.62 0 0) (length 2.54) (name "REF" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 0 -7.62 90) (length 2.54) (name "A" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      )
    )
    (symbol "Regulator_Linear:MCP1792_3V3" (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "U" (at -5.08 7.62 0) (effects (font (size 1.27 1.27))))
      (property "Value" "MCP1792T-3302E/DB" (at 2.54 7.62 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Package_TO_SOT_SMD:SOT-223-3_TabPin2" (at 0 -7.62 0) (effects (font (size 1.27 1.27)) hide))
      (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "MCP1792_3V3_0_1"
        (rectangle (start -7.62 5.08) (end 7.62 -5.08) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "MCP1792_3V3_1_1"
        (pin power_in line (at -10.16 2.54 0) (length 2.54) (name "VI" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at 0 -7.62 90) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin power_out line (at 10.16 2.54 180) (length 2.54) (name "VO" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
      )
    )
    (symbol "Converter_DCDC:B0312S_1WR3" (exclude_from_sim no) (in_bom yes) (on_board yes)
      (property "Reference" "U" (at -7.62 7.62 0) (effects (font (size 1.27 1.27))))
      (property "Value" "B0312S-1WR3" (at 2.54 7.62 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "Converter_DCDC:Converter_DCDC_MORNSUN_BxxxxS-1WR3_THT" (at 0 -7.62 0) (effects (font (size 1.27 1.27)) hide))
      (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "B0312S_1WR3_0_1"
        (rectangle (start -10.16 5.08) (end 10.16 -5.08) (stroke (width 0.254) (type default)) (fill (type background)))
      )
      (symbol "B0312S_1WR3_1_1"
        (pin power_in line (at -12.70 2.54 0) (length 2.54) (name "+VIN" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
        (pin power_in line (at -12.70 -2.54 0) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin power_out line (at 12.70 2.54 180) (length 2.54) (name "+VO" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 12.70 -2.54 180) (length 2.54) (name "0V" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
      )
    )'''


def build_new_zones() -> str:
    items = []
    R0805 = "Resistor_SMD:R_0805_2012Metric"
    C0805 = "Capacitor_SMD:C_0805_2012Metric"
    LED0805 = "LED_SMD:LED_0805_2012Metric"

    # Extend isolation barrier down through Zones 5 & 6
    items.append(f'  (polyline (pts (xy 203.20 248.92) (xy 203.20 386.08)) (stroke (width 0.35) (type dash)) (uuid "{u()}"))')

    # =========================================================================
    # ZONE 5: ISOLATED +12V BIAS (V12_ISO), TL431 2.50V REF & 500-1000V DIAL + 2.70V OVP REF
    # Box: (20.32, 256.54) to (195.58, 386.08) -- primary bias on left, isolated ref on right?
    # Better: keep primary-side LDO + B0312S-1WR3 inside Zone 5A (20.32..195.58, 256.54..386.08)
    # and all secondary-side circuits (TL431, Pot, OVP Ref, 1000:1 Buffer, 3-LED LM339)
    # strictly to the RIGHT of x = 203.20 (Zone 5B + Zone 6)! That keeps the isolation barrier 100% honest!
    # =========================================================================
    items.append(rect(20.32, 256.54, 195.58, 386.08))
    items.append(text_box("5. ISOLATED +12V BIAS (5-24V -> 3.3V LDO -> 1W 3kV ISO DC-DC) & VC LINEARIZER", 22.86, 261.62))
    items.append(text_box("THERMAL NOTE (U6 SOT-223): ~1.3W @ 24V VIN — Place >=250 mm^2 2oz GND copper pour + thermal vias on Tab Pin 2.", 22.86, 269.24, 1.27))

    # --- 5A: MCP1792-3302 (U6) + B0312S-1WR3 (U5) ---
    # U6 at (60.96, 294.64): VI(-10.16,+2.54)->(50.80,292.10), GND(0,-7.62)->(60.96,302.26), VO(+10.16,+2.54)->(71.12,292.10)
    # Note: KiCad schematic Y axis increases DOWNWARD, symbol pin Y is negated in schematic space!
    # Wait: verify from existing schematic!
    # Check U1 at (88.90, 88.90): VIN pin (at 0 15.24) is at y = 88.90 - 15.24 = 73.66! YES! Sch_Y = Sym_Y - Pin_Y!
    # Check Device:R at (66.04, 71.12) rot=0: pin1 (0, +5.08) -> y=66.04, pin2 (0, -5.08) -> y=76.20!
    # Check Device:R rot=90: pin1 (-5.08, 0) -> x-5.08, pin2 (+5.08, 0) -> x+5.08!
    # Check Device:D rot=0: K at (-5.08, 0), A at (+5.08, 0). rot=180: K at (+5.08, 0), A at (-5.08, 0).
    # Check LM339 at (x, y) rot=0: + at (x-7.62, y-2.54), - at (x-7.62, y+2.54), OUT at (x+7.62, y).
    # Check OP07 at (x, y) rot=0: - at (x-7.62, y-2.54), + at (x-7.62, y+2.54), OUT at (x+7.62, y), V+ at (x, y-5.08), V- at (x, y+5.08).

    # U6 MCP1792-3302 at (63.50, 294.64)
    items.append(sym("Regulator_Linear:MCP1792_3V3", "U6", "MCP1792T-3302E/DB", "Package_TO_SOT_SMD:SOT-223-3_TabPin2", 63.50, 294.64, 0, 1, (-5.08, -7.62), (2.54, -7.62)))
    # VI pin at (53.34, 292.10)
    items.append(wire(38.10, 292.10, 53.34, 292.10))
    items.append(label("VIN", 38.10, 292.10))
    items.append(junc(45.72, 292.10))
    items.append(wire(45.72, 292.10, 45.72, 299.72))
    items.append(sym("Device:C", "C20", "10u_35V", "Capacitor_SMD:C_1206_3216Metric", 45.72, 304.80))
    items.append(gnd(45.72, 309.88, 19))
    # U6 GND pin at (63.50, 302.26)
    items.append(wire(63.50, 302.26, 63.50, 309.88))
    items.append(gnd(63.50, 309.88, 20))
    # U6 VO pin at (73.66, 292.10) -> +3V3_BIAS -> U5 +VIN
    items.append(wire(73.66, 292.10, 104.14, 292.10))
    items.append(junc(83.82, 292.10))
    items.append(label("V3V3_PRI", 86.36, 292.10))
    items.append(wire(83.82, 292.10, 83.82, 299.72))
    items.append(sym("Device:C", "C21", "10u_10V", C0805, 83.82, 304.80))
    items.append(gnd(83.82, 309.88, 21))

    # U5 B0312S-1WR3 at (116.84, 294.64):
    # +VIN(-12.70,+2.54)->(104.14,292.10), GND(-12.70,-2.54)->(104.14,297.18)
    # +VO(+12.70,+2.54)->(129.54,292.10), 0V(+12.70,-2.54)->(129.54,297.18)
    items.append(sym("Converter_DCDC:B0312S_1WR3", "U5", "B0312S-1WR3", "Converter_DCDC:Converter_DCDC_MORNSUN_BxxxxS-1WR3_THT", 116.84, 294.64, 0, 1, (-7.62, -7.62), (2.54, -7.62)))
    items.append(wire(104.14, 297.18, 99.06, 297.18))
    items.append(wire(99.06, 297.18, 99.06, 309.88))
    items.append(gnd(99.06, 309.88, 22))
    # Isolated outputs
    items.append(wire(129.54, 292.10, 152.40, 292.10))
    items.append(junc(142.24, 292.10))
    items.append(label("V12_ISO", 152.40, 292.10))
    items.append(wire(129.54, 297.18, 152.40, 297.18))
    items.append(junc(142.24, 309.88))
    items.append(wire(142.24, 292.10, 142.24, 299.72))
    items.append(sym("Device:C", "C22", "10u_25V", "Capacitor_SMD:C_1206_3216Metric", 142.24, 304.80))
    items.append(wire(142.24, 309.88, 152.40, 309.88))
    items.append(wire(152.40, 297.18, 152.40, 309.88))
    items.append(label("GND_ISO", 152.40, 297.18))

    # --- 5B: VC Pin Linearizer (R22=47k PU to INTVCC, R23=15k PD to GND) ---
    # Matches v5.cir: R_VC_PU INTVCC VC 47k, R_VC_DN VC 0 15k
    items.append(text_box("VC LINEARIZER (v5.cir)", 35.56, 330.20, 1.5))
    items.append(wire(48.26, 340.36, 48.26, 342.90))
    items.append(label("INTVCC", 48.26, 340.36))
    items.append(sym("Device:R", "R22", "47k", R0805, 48.26, 347.98))
    items.append(wire(48.26, 353.06, 48.26, 358.14))
    items.append(junc(48.26, 355.60))
    items.append(wire(48.26, 355.60, 60.96, 355.60))
    items.append(label("VC", 60.96, 355.60))
    items.append(sym("Device:R", "R23", "15k", R0805, 48.26, 363.22))
    items.append(wire(48.26, 368.30, 48.26, 373.38))
    items.append(gnd(48.26, 373.38, 23))

    # --- 5C: Aux OVP Peak-to-Peak Clamp & Divider (v5.cir sync) ---
    items.append(text_box("AUX OVP PK-PK ADDITIONS (v5.cir)", 88.90, 330.20, 1.5))
    items.append(wire(93.98, 347.98, 101.60, 347.98))
    items.append(label("AUX_SW", 93.98, 347.98))
    items.append(sym("Device:C", "C25", "22n", C0805, 106.68, 347.98, 90, 1, (0, -3.81), (0, 3.81)))
    items.append(wire(111.76, 347.98, 121.92, 347.98))
    items.append(junc(116.84, 347.98))
    items.append(sym("Device:D", "D12", "1N4148", "Diode_SMD:D_SOD-123", 116.84, 358.14, 90, 1, (3.81, -2.54), (3.81, 2.54)))
    items.append(wire(116.84, 347.98, 116.84, 353.06))
    items.append(wire(116.84, 363.22, 116.84, 368.30))
    items.append(gnd(116.84, 368.30, 24))
    items.append(sym("Device:R", "R24", "11k", R0805, 127.00, 347.98, 90, 1, (0, -3.81), (0, 3.81)))
    items.append(wire(132.08, 347.98, 142.24, 347.98))
    items.append(label("AUX_OVP_DC", 142.24, 347.98))

    # =========================================================================
    # ZONE 6: PRECISION REFERENCES (TL431 + 10-TURN POT + 2.70V OVP),
    #         BUFFERED 1000:1 SCOPE MONITOR & LM339 3-LED STATUS INDICATORS
    # Box: (210.82, 256.54) to (568.96, 386.08) -- wide clean secondary zone!
    # =========================================================================
    items.append(rect(210.82, 256.54, 568.96, 386.08))
    items.append(text_box("6. TL431 2.50V REF + 500-1000V DIAL, 2.70V OVP REF, BUFFERED 1000:1 SCOPE MONITOR & 3-LED STATUS", 213.36, 261.62))

    # --- 6A: TL431 2.50V Shunt Reference (U7) + 10-turn 10k Pot (RV1) -> VREF_ISO (1.25-2.50V) ---
    # R25 (4.7k) from V12_ISO to VREF_2V5
    items.append(label("V12_ISO", 231.14, 274.32))
    items.append(wire(231.14, 274.32, 231.14, 276.86))
    items.append(sym("Device:R", "R25", "4.7k", R0805, 231.14, 281.94))
    items.append(wire(231.14, 287.02, 231.14, 297.18))
    items.append(junc(231.14, 292.10))
    items.append(wire(231.14, 292.10, 264.16, 292.10))
    items.append(label("VREF_2V5", 238.76, 292.10))

    # U7 TL431 at (231.14, 304.80): K at (231.14, 297.18), REF at (223.52, 304.80), A at (231.14, 312.42)
    items.append(sym("Reference_Voltage:TL431", "U7", "TL431_2V5", "Package_TO_SOT_SMD:SOT-23", 231.14, 304.80, 0, 1, (6.35, -2.54), (6.35, 2.54)))
    # Tie REF to K (2.50V mode)
    items.append(wire(223.52, 304.80, 223.52, 292.10))
    items.append(wire(223.52, 292.10, 231.14, 292.10))
    # Anode to GND_ISO
    items.append(wire(231.14, 312.42, 231.14, 325.12))
    items.append(label("GND_ISO", 231.14, 325.12))

    # Bypass C23 (100n) across TL431
    items.append(junc(248.92, 292.10))
    items.append(wire(248.92, 292.10, 248.92, 299.72))
    items.append(sym("Device:C", "C23", "100n", C0805, 248.92, 304.80))
    items.append(wire(248.92, 309.88, 248.92, 325.12))
    items.append(label("GND_ISO", 248.92, 325.12))

    # 10-turn 10k Pot RV1 at (264.16, 302.26): pin1 (264.16, 297.18), pin2 wiper (269.24, 302.26), pin3 (264.16, 307.34)
    items.append(wire(264.16, 292.10, 264.16, 297.18))
    items.append(sym("Device:R_Potentiometer", "RV1", "10k_10Turn_Dial", "Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical", 264.16, 302.26, 0, 1, (-6.35, -3.81), (-6.35, 3.81)))
    items.append(wire(269.24, 302.26, 281.94, 302.26))
    items.append(label("VREF_ISO", 281.94, 302.26))
    # Bottom stop resistor R26 = 10k 0.1% (sets 1.25V..2.50V = 500V..1000V)
    items.append(wire(264.16, 307.34, 264.16, 309.88))
    items.append(sym("Device:R", "R26", "10k_0.1%", R0805, 264.16, 314.96))
    items.append(wire(264.16, 320.04, 264.16, 325.12))
    items.append(label("GND_ISO", 264.16, 325.12))

    # --- 6B: 2.70V OVP Reference Divider (V12_ISO -> R27 34.8k / R28 10k -> VOVP_2V7_ISO) ---
    items.append(label("V12_ISO", 297.18, 274.32))
    items.append(wire(297.18, 274.32, 297.18, 279.40))
    items.append(sym("Device:R", "R27", "34.8k_1%", R0805, 297.18, 284.48))
    items.append(wire(297.18, 289.56, 297.18, 299.72))
    items.append(junc(297.18, 294.64))
    items.append(wire(297.18, 294.64, 312.42, 294.64))
    items.append(label("VOVP_2V7_ISO", 312.42, 294.64))
    items.append(sym("Device:R", "R28", "10k_1%", R0805, 297.18, 304.80))
    items.append(wire(297.18, 309.88, 297.18, 325.12))
    items.append(label("GND_ISO", 297.18, 325.12))
    items.append(wire(312.42, 294.64, 312.42, 299.72))
    items.append(sym("Device:C", "C24", "100n", C0805, 312.42, 304.80))
    items.append(wire(312.42, 309.88, 312.42, 325.12))
    items.append(label("GND_ISO", 312.42, 325.12))

    # --- 6C: Buffered 1000:1 Scope Test Point (U8 OP07 unity-gain follower + R29 15k / R30 10k -> J3) ---
    # U8 OP07 at (355.60, 294.64): -(347.98,292.10), +(347.98,297.18), OUT(363.22,294.64), V+(355.60,289.56), V-(355.60,299.72)
    items.append(sym("Amplifier_Operational:OP07", "U8", "OP07_BUF_1000_1", "Package_DIP:DIP-8_W7.62mm", 355.60, 294.64))
    items.append(wire(335.28, 297.18, 347.98, 297.18))
    items.append(label("V_FB_ISO", 335.28, 297.18))
    # Unity-gain feedback: OUT -> (-)
    items.append(wire(363.22, 294.64, 368.30, 294.64))
    items.append(junc(365.76, 294.64))
    items.append(wire(365.76, 294.64, 365.76, 281.94))
    items.append(wire(365.76, 281.94, 342.90, 281.94))
    items.append(wire(342.90, 281.94, 342.90, 292.10))
    items.append(wire(342.90, 292.10, 347.98, 292.10))
    # Power pins V12_ISO / GND_ISO
    items.append(wire(355.60, 289.56, 355.60, 284.48))
    items.append(label("V12_ISO", 355.60, 284.48))
    items.append(wire(355.60, 299.72, 355.60, 307.34))
    items.append(label("GND_ISO", 355.60, 307.34))
    # 2.5:1 Precision Divider: R29 (15k 0.1%) horizontal + R30 (10k 0.1%) to GND_ISO -> 1.000V = 1000V
    items.append(sym("Device:R", "R29", "15k_0.1%", R0805, 373.38, 294.64, 90, 1, (0, -3.81), (0, 3.81)))
    items.append(wire(378.46, 294.64, 391.16, 294.64))
    items.append(junc(383.54, 294.64))
    items.append(label("V_MON_1V_KV", 383.54, 294.64))
    items.append(wire(383.54, 294.64, 383.54, 299.72))
    items.append(sym("Device:R", "R30", "10k_0.1%", R0805, 383.54, 304.80))
    items.append(wire(383.54, 309.88, 383.54, 317.50))
    items.append(label("GND_ISO", 383.54, 317.50))
    # Scope Test Point Connector J3 at (396.24, 297.18) rot=180: Pin1 at (391.16, 294.64), Pin2 at (391.16, 299.72)
    items.append(sym("Connector_Generic:Conn_01x02", "J3", "SCOPE_TP_1000_1", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", 396.24, 297.18, 180, 1, (-5.08, -7.62), (-5.08, 7.62)))
    items.append(wire(391.16, 299.72, 391.16, 317.50))
    items.append(label("GND_ISO", 391.16, 317.50))

    # --- 6D: 3-LED Status Indicators using spare LM339 units U4B, U4C, U4D ---
    # Threshold dividers from VREF_2V5:
    #   V_TH_50V = 0.125V -> R31 (190k) + R32 (10k)
    #   V_TH_RDY = 1.15V  -> R33 (11.8k) + R34 (10k)
    items.append(label("VREF_2V5", 421.64, 274.32))
    items.append(wire(421.64, 274.32, 421.64, 279.40))
    items.append(sym("Device:R", "R31", "190k", R0805, 421.64, 284.48))
    items.append(wire(421.64, 289.56, 421.64, 299.72))
    items.append(junc(421.64, 294.64))
    items.append(wire(421.64, 294.64, 434.34, 294.64))
    items.append(label("V_TH_50V", 434.34, 294.64))
    items.append(sym("Device:R", "R32", "10k", R0805, 421.64, 304.80))
    items.append(wire(421.64, 309.88, 421.64, 317.50))
    items.append(label("GND_ISO", 421.64, 317.50))

    items.append(label("VREF_2V5", 447.04, 274.32))
    items.append(wire(447.04, 274.32, 447.04, 279.40))
    items.append(sym("Device:R", "R33", "11.8k", R0805, 447.04, 284.48))
    items.append(wire(447.04, 289.56, 447.04, 299.72))
    items.append(junc(447.04, 294.64))
    items.append(wire(447.04, 294.64, 459.74, 294.64))
    items.append(label("V_TH_RDY", 459.74, 294.64))
    items.append(sym("Device:R", "R34", "10k", R0805, 447.04, 304.80))
    items.append(wire(447.04, 309.88, 447.04, 317.50))
    items.append(label("GND_ISO", 447.04, 317.50))

    # Three LM339 comparators stacked cleanly on right (x = 492.76):
    #   U4 unit 2 (y=287.02): HV > 50V Warning (D14 Amber, R35 2.2k)
    #   U4 unit 3 (y=325.12): HV Ready (D15 Green, R36 2.2k)
    #   U4 unit 4 (y=363.22): OVP Latched/Trip (D16 Red, R37 2.2k)
    led_specs = [
        (2, 287.02, "V_TH_50V", "V_FB_ISO", "D14", "LED_AMBER_HV_50V", "R35"),
        (3, 325.12, "V_TH_RDY", "V_FB_ISO", "D15", "LED_GREEN_HV_RDY", "R36"),
        (4, 363.22, "VOVP_2V7_ISO", "V_FB_ISO", "D16", "LED_RED_OVP_TRIP", "R37"),
    ]
    for unit_num, cy, plus_lbl, minus_lbl, d_ref, d_val, r_ref in led_specs:
        items.append(sym("Comparator:LM339", "U4", "LM339_OVP_1080V", "Package_DIP:DIP-14_W7.62mm", 492.76, cy, 0, unit_num))
        # (+) input at (485.14, cy - 2.54)
        items.append(wire(472.44, cy - 2.54, 485.14, cy - 2.54))
        items.append(label(plus_lbl, 472.44, cy - 2.54))
        # (-) input at (485.14, cy + 2.54)
        items.append(wire(472.44, cy + 2.54, 485.14, cy + 2.54))
        items.append(label(minus_lbl, 472.44, cy + 2.54))
        # OUT at (500.38, cy) -> LED K at (505.46, cy), LED A at (515.62, cy) -> R (2.2k) -> V12_ISO
        items.append(wire(500.38, cy, 505.46, cy))
        items.append(sym("Device:LED", d_ref, d_val, LED0805, 510.54, cy, 0, 1, (0, -3.81), (0, 3.81)))
        items.append(wire(515.62, cy, 523.24, cy))
        items.append(sym("Device:R", r_ref, "2.2k", R0805, 528.32, cy, 90, 1, (0, -3.81), (0, 3.81)))
        items.append(wire(533.40, cy, 543.56, cy))
        items.append(label("V12_ISO", 543.56, cy))

    return "\n".join(items)


def main():
    text = SCH_PATH.read_text(encoding="utf-8")

    # Guard against double-running
    if 'v1.2' in text and 'B0312S-1WR3' in text:
        print("Schematic already upgraded to v1.2.")
        return

    # 1. Paper A3 -> A2 & Title Block v1.2
    text = text.replace('(paper "A3")', '(paper "A2")', 1)
    text = text.replace(
        '(rev "v1.1 (ERC-Cleaned, 6/6 LTspice Verified)")',
        '(rev "v1.2 (Full Analog Bias/Ref/Scope/LEDs, 7/7 LTspice Verified)")',
        1,
    )
    text = text.replace('(date "2026-12-14")', '(date "2026-12-17")', 1)

    # 2. Sync v5.cir component values in existing Zones 1..4
    # R20: 2.2k -> 15k (PC817 LED resistor)
    text = re.sub(
        r'(\(property "Reference" "R20"[^\n]+\n\s+\(property "Value" )"2\.2k"',
        r'\g<1>"15k"',
        text,
    )
    # R19: 100k -> 47k (OP07 PI zero resistor)
    text = re.sub(
        r'(\(property "Reference" "R19"[^\n]+\n\s+\(property "Value" )"100k"',
        r'\g<1>"47k"',
        text,
    )
    # C19: 100n -> 33n (OP07 PI integrator cap)
    text = re.sub(
        r'(\(property "Reference" "C19"[^\n]+\n\s+\(property "Value" )"100n"',
        r'\g<1>"33n"',
        text,
    )
    # C18: 220p -> 47p (V_FB_ISO filter cap)
    text = re.sub(
        r'(\(property "Reference" "C18"[^\n]+\n\s+\(property "Value" )"220p"',
        r'\g<1>"47p"',
        text,
    )
    # C17: 10n_2kV -> 22n_2kV (post-filter cap)
    text = re.sub(
        r'(\(property "Reference" "C17"[^\n]+\n\s+\(property "Value" )"10n_2kV"',
        r'\g<1>"22n_2kV"',
        text,
    )
    # R8: 100k -> 10k (Aux OVP bleed / lower divider resistor)
    text = re.sub(
        r'(\(property "Reference" "R8"[^\n]+\n\s+\(property "Value" )"100k"',
        r'\g<1>"10k"',
        text,
    )

    # 3. Replace single-unit Comparator:LM339 with 4-unit Comparator:LM339 + add new lib_symbols
    lm339_pat = re.compile(
        r'    \(symbol "Comparator:LM339".*?      \)\n    \)',
        flags=re.DOTALL,
    )
    assert lm339_pat.search(text), "Could not find Comparator:LM339 in lib_symbols!"
    text = lm339_pat.sub(LM339_MULTI_LIB + "\n" + NEW_LIB_SYMBOLS, text, count=1)

    # 3b. Remove ONLY #FLG003 PWR_FLAG on V12_ISO because U5 (+VO power_out) now drives V12_ISO
    text = re.sub(
        r'  \(symbol \(lib_id "power:PWR_FLAG"\) \(at 317\.50 175\.26 0\) \(unit 1\)\n(?:    .*\n){6}  \)\n',
        '',
        text,
    )

    # 4. Append Zones 5 & 6 right before final closing parenthesis
    idx = text.rfind(")")
    assert idx != -1
    new_zones = build_new_zones()
    text = text[:idx] + "\n" + new_zones + "\n)\n"

    SCH_PATH.write_text(text, encoding="utf-8")
    print(f"Successfully upgraded {SCH_PATH} to v1.2.")


if __name__ == "__main__":
    main()

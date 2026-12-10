# SBC Enclosure Fit-Test Print Library

Standalone library of quick-printing, 100% support-free calibration coupons for verifying FDM tolerances across the **Plopli SBC Enclosure** family before committing to multi-hour full-shell prints.

---

## Included Test Prints (`stl/` + `step/`)

All **50 printable parts** across the baseline suite (`11` plates), Rev 2 Tolerance-Resilient Mechanism Benchmark Suite (`32` parts, Section 5), and Rev 3 Locked Confirmation Plate (`7` parts, Section 6) rest flat at `Z = 0.00 mm` with zero supports required and ship as paired `stl/<name>.stl` (`0.08 mm` mesh) and `step/<name>.step` (exact B-Rep, mm) files (baseline table below lists the 11 original calibration plates; Sections 5 & 6 cover the 39 new mechanism/confirmation parts):

| Part Stem (`stl/<name>.stl` + `step/<name>.step`) | Dimensions (mm) | Material | Purpose & Features Tested |
| :--- | :--- | :--- | :--- |
| `Pin_Socket_Fit_Test_Coupon` | `49.7 × 38.2 × 7.6` | PETG / ABS / ASA | **v3 Extended Pin/Socket Coupon:** 3 marked female sockets (`Ø2.80 / 3.00 / 3.20 mm` with `45°` lead-in funnels) + **11 marked male pins (`Ø2.00 – Ø3.00 mm` in `0.10 mm` steps** across 2 rows: Row 1 `1–6` `-Y` notches; Row 2 `+Y` keyway + `1–5` `-Y` notches). |
| `Example_Test_Set_Single_Stack` | `36.8 × 14.0 × 20.7` | PETG / ABS / ASA | **Single-Stack Test Set:** 1-column Female-Base stacking assembly (`14 × 14 mm` Base pedestal tile + `15.00 mm` stacking standoff + top flanged Locking Plug). |
| `Combined_Enclosure_Fit_Test_Coupon` | `116.0 × 73.5 × 15.0` | PETG / ABS / ASA | **v3 Combined Coupon:** **5-step Option A rabbet bar (`1.85 / 1.80 / 1.75 / 1.95 / 2.10 mm` lips**, `0.25..0.00 mm` clearance, 1–5 notches) + `12 mm` inverted Lid gauge + 11-pin/3-bore strip + `15 mm` `Y-` dovetail wing & **11 progressively tighter male rail stubs** (`w_out = 11.20–12.20 mm` across 2 rows). |
| `Feet_Pocket_Test_Block` | `56.0 × 22.0 × 4.8` | PETG / ABS / ASA | **v2 Support-Free 3-Bay Floor Block:** `2.40 mm` Base floor panel printed bottom-down testing 3 bridge-safe foot pocket designs (1–3 top-rim notches). |
| `Feet_Test_TPU_95A` | `40.05 × 10.2 × 6.45` | **95A TPU** | **v2 TPU Feet (3 designs):** Bay 1 through-floor barbed snap stud, Bay 2 tapered dovetail snap plug, Bay 3 straight friction plug (1–3 radial rim notches). |
| `Feet_Test_Rigid_PLA_PETG_ABS` | `39.93 × 10.0 × 6.45` | **PLA / PETG / ABS / ASA** | **v2 Rigid Feet (3 designs):** Bay 1 split-prong through-floor clip, Bay 2 4-petal cross-slotted dovetail plug, Bay 3 straight slip/glue plug (1–3 radial rim notches). |
| `VESA_M4_Slot_Width_Gauge` | `54.0 × 15.0 × 14.0` | PETG / ABS / ASA | **VESA M4 Width Gauge:** 3-bay M4 thumbscrew U-slot gauge (`4.30 / 4.60 / 5.00 mm`, i.e. `R = 2.15 / 2.30 / 2.50 mm`) with `15.0 mm` step-out walls (`6.00 mm` screw-to-wall offset). |
| `VESA_100mm_Dual_Ear_Fit_Jig` | `114.0 × 18.0 × 15.0` | PETG / ABS / ASA | **VESA 100 mm Dual-Ear Jig:** 1:1 BenQ PD2720U `100.00 mm` pitch dual-ear spine + **`4.30 mm`** U-slots + `45°` lower gusset + `15.0 mm` step-out wall. |
| `Coupon_Dovetail_Socket_Set` | `82.0 × 10.4 × 20.0` | PETG / ABS / ASA | **Flush Dovetail Socket Block:** Upright `20.0 mm` `Y+` wall (`2.40 mm` wall + `45°` corbeled boss) with 3 canonical wings and horizontal `Ø2.80 / 3.00 / 3.20 mm` blind sockets (`4.40 mm` deep, `1.00 mm` rear backing, `2.8 / 3.0 / 3.2` top labels). |
| `Coupon_Dovetail_Key_Set` | `43.2 × 20.0 × 4.7` | PETG / ABS / ASA | **Flush Dovetail Keys (3×):** Flat-printed `20.0 mm` keys (`tol_k = 0.40`, `tol_y = 0.30`) with flush `4.80 × 8.00 × 2.00 mm` stadium tweezer pockets, `Ø2.90 / 3.10 / 3.30 mm` through-bores + `45°` entry funnels, and `2.9 / 3.1 / 3.3` labels. |
| `Coupon_Tweezer_Pins_11x` | `112.0 × 12.5 × 8.5` | PETG / ABS / ASA | **Tweezer-Grab Shear Pins (11×):** Cap-down `Ø2.00–Ø3.00 mm` (`0.10 mm` steps) pins with uniform `4.40 × 3.00 × 2.00 mm` stadium heads, `0.40 mm` root collars, `1.20 mm` conical tips, and labeled snip-off carrier rail (`2.0`–`3.0`). |

---

## Print-Verified Golden Tolerances (Locked Across Enclosures)

Physical print testing on a `0.40 mm` FDM nozzle locked the legacy **PLA-HW** profile (`2026-12-04`, default `material_profile="pla_hw"` in `enclosure_primitives.py`).

> **2026-12-10 Locked Rev 3 Cross-Polymer Standard (`material_profile="rev3_universal"`):** Empirically selected from Section 5 PLA evaluation to replace tight straight-pin friction fits across PLA-HW and engineering polymers — **D1 Flat-Printed Bayonet Cam Lock** (`5.60 mm` locked neck, `11.40 ↔ 7.64 mm` slope-matched key with `0.35 mm` bed chamfers) + **Hardened S2 3-Jaw Compliant Collet** (`Ø2.45 mm` throat, `0.60 × 4.80 mm` slots with `Ø1.10 mm` relief holes, `Ø3.45 × 0.50` funnel, `0.35 mm` outer chamfer) with universal **`Ø2.20 / Ø2.45 mm` beaded pin** (`≤ Ø2.48 mm` M2.5 PCB pass-through ceiling). Ready for SUNLU ASA confirmation via Section 6 (`Coupon_D1_S2_Final_SUNLU_ASA.3mf`) before rolling out to enclosure repos.

| Interface | PLA-HW Locked Winner (`2026-12-04`) | Engineering Polymer (Pending) | Nominal Clearance / Notes |
| :--- | :--- | :--- | :--- |
| **Sliding Dovetail Keys (`8 ↔ 12 mm`)** | **5-notch stub (`w_outer = 11.60 mm`, `w_inner = 7.60 mm`, `tol_k = 0.20 mm`)** | Baseline `11.20 mm` (`tol_k = 0.40 mm`, pending) | Snug, zero-rattle interlock (`0.20 mm` lateral / `0.30 mm` depth, `0.80 mm × 45°` bottom lead-in chamfer) |
| **Flush Dovetail Locking Pin Mechanism** | **Wall socket `Ø2.80 mm` / Key bore `Ø2.90 mm` / Pin shaft `Ø2.50 mm`** | `Ø3.00 / Ø3.10 / Ø2.10 mm` (pending) | `4.80 × 8.00 × 2.00 mm` stadium pocket, `4.40 × 3.00 × 2.00 mm` head, `+0.10 mm` key oversize, retention strictly in `4.40 mm` blind wall socket |
| **Standoff Pin & Female Socket (`M2.5`)** | **`+Y` 1-notch / 3-notch (`Ø2.60 mm` pin in `Ø2.80 mm` socket)** | `Ø2.10–2.30 mm` in `Ø2.80–3.00 mm` (pending) | `+0.20 mm` diametral (`0.10 mm` radial) slip-fit on PLA-HW; **root collar capped at `≤ Ø2.68 mm`** (`R ≤ 1.34 mm`) inside `Ø2.75 mm` M2.5 PCB holes |
| **Option A Rabbet Seam** | **4-notch Base lip (`1.95 mm`) / `1.80 mm` (`0.30 mm` clr)** | Same sweep (`1.75–2.10 mm`) | Positive shell interlock with `0.80 mm × 45°` top mating chamfer & `1.60 mm` `45°` internal Base corbel |
| **VESA 100×100 M4 U-Slot** | **1-notch slot (`4.30 mm` / `R = 2.15 mm`)** | `4.30 mm` (`R = 2.15 mm`) | `0.15 mm` per flank over M4 (`Ø4.00 mm`); dual-ear `100.00 mm` jig verified on BenQ PD2720U + Ergotron plate with `M4 × 12–14 mm` SHCS |
| **Through-Floor Snap-In Feet** | **Bay 1 (`Ø5.20 mm` through-hole) + Rigid Split-Prong Clip** | Same (`95A TPU` or rigid) | `0.25 mm` radial (`Ø4.70 mm` neck, `1.10 mm` kerf); zero mid-air bridging |

---

## 1. Pin/Socket & Combined Rabbet/Dovetail Coupons (v3 Calibration)

![Pin/Socket Coupon and Single-Stack Test Set](renders/render_01_pin_socket_and_stack.png)

![Combined Rabbet, Pin/Socket, and Dovetail Coupon](renders/render_02_combined_enclosure_coupon.png)

### Extended Pin Range (`1.00 – 1.50 mm` Radii)
Both `Pin_Socket_Fit_Test_Coupon.stl` and `Combined_Enclosure_Fit_Test_Coupon.stl` keep the `R = 1.40 / 1.50 / 1.60 mm` (`Ø2.80 / 3.00 / 3.20 mm`) female bores while extending the test pins to **11 marked pins** (`R = 1.00..1.50 mm` in `0.05 mm` radial steps on `R = 3.20 mm` grip caps) arranged in two rows. Row 1 (`R = 1.00..1.25 mm`) uses `1..6` radial `-Y` notches with a smooth `+Y` rim; Row 2 (`R = 1.30..1.50 mm`) adds a broad **`+Y` back keyway notch** plus `1..5` radial `-Y` notches:

| Cap Marking | Pin Radius (`R`) | Pin Diameter (`Ø`) | Root Collar (`R`) | Diametral Clearance in `Ø2.80` / `Ø3.00` / `Ø3.20` |
| :---: | :---: | :---: | :---: | :---: |
| `1` (`-Y` notch) | `1.00 mm` | `Ø2.00 mm` | `1.20 mm` | `+0.80` / `+1.00` / `+1.20 mm` |
| `2` (`-Y` notches) | `1.05 mm` | `Ø2.10 mm` | `1.25 mm` | `+0.70` / `+0.90` / `+1.10 mm` |
| `3` (`-Y` notches) | `1.10 mm` | `Ø2.20 mm` | `1.30 mm` | `+0.60` / `+0.80` / `+1.00 mm` |
| `4` (`-Y` notches) | `1.15 mm` | `Ø2.30 mm` | `1.35 mm` | `+0.50` / `+0.70` / `+0.90 mm` |
| `5` (`-Y` notches) | `1.20 mm` | `Ø2.40 mm` | `1.35 mm` | `+0.40` / `+0.60` / `+0.80 mm` |
| `6` (`-Y` notches) | `1.25 mm` | `Ø2.50 mm` | `1.35 mm` | `+0.30` / `+0.50` / `+0.70 mm` |
| `+Y` keyway + `1` | `1.30 mm` | `Ø2.60 mm` | `1.35 mm` | `+0.20` / `+0.40` / `+0.60 mm` |
| `+Y` keyway + `2` | `1.35 mm` | `Ø2.70 mm` | `1.35 mm` (straight) | `+0.10` / `+0.30` / `+0.50 mm` |
| `+Y` keyway + `3` | `1.40 mm` | `Ø2.80 mm` | `1.40 mm` (straight) | `0.00` / `+0.20` / `+0.40 mm` |
| `+Y` keyway + `4` | `1.45 mm` | `Ø2.90 mm` | `1.45 mm` (straight) | `-0.10` / `+0.10` / `+0.30 mm` |
| `+Y` keyway + `5` | `1.50 mm` | `Ø3.00 mm` | `1.50 mm` (straight) | `-0.20` / `0.00` / `+0.20 mm` |

*(Note: Pins `1.00–1.30 mm` keep root collars `≤ 1.35 mm < 1.375 mm` to clear standard `Ø2.75 mm` M2.5 PCB mounting holes; larger pins `1.35–1.50 mm` are straight cylinders for testing `Ø2.80 / 3.00 / 3.20 mm` female socket tightness.)*

### 11-Step `Y-` Dovetail Calibration Set (`11.20 – 12.20 mm`)
The female `Y-` dovetail wing (`w_in = 8.00 mm`, `w_out = 12.00 mm`, `dx = 5.00 mm`, `15.0 mm` tall) remains unchanged while `Combined_Enclosure_Fit_Test_Coupon` now includes **11 male dovetail rail stubs** (`w_out = 11.20–12.20 mm` in `0.10 mm` steps) arranged in two rows below the pins: **Row A** (`11.20–11.70 mm`, flat back, `1..6` top-back notches) and **Row B** (`11.80–12.20 mm`, stepped rear corners, `1..5` top-back notches):

| Back Style & Notches | `tol_k` | `tol_y` | Neck / Tip Width (`w_in` / `w_out`) | Verified Min 3D Clearance / Interference |
| :---: | :---: | :---: | :---: | :---: |
| Flat back, `1` | `0.40 mm` | `0.30 mm` | `7.20` / `11.20 mm` | `0.2600 mm` (baseline) |
| Flat back, `2` | `0.35 mm` | `0.275 mm` | `7.30` / `11.30 mm` | `0.2228 mm` |
| Flat back, `3` | `0.30 mm` | `0.25 mm` | `7.40` / `11.40 mm` | `0.1857 mm` (medium) |
| Flat back, `4` | `0.25 mm` | `0.20 mm` | `7.50` / `11.50 mm` | `0.1578 mm` (FDM sweet spot) |
| Flat back, `5` | `0.20 mm` | `0.15 mm` | `7.60` / `11.60 mm` | `0.1300 mm` (snug) |
| Flat back, `6` | `0.15 mm` | `0.10 mm` | `7.70` / `11.70 mm` | `0.1000 mm` (tight) |
| Stepped back, `1` | `0.10 mm` | `0.10 mm` | `7.80` / `11.80 mm` | `0.0557 mm` |
| Stepped back, `2` | `0.05 mm` | `0.10 mm` | `7.90` / `11.90 mm` | `0.0093 mm` |
| Stepped back, `3` | `0.00 mm` | `0.10 mm` | `8.00` / `12.00 mm` | `0.00 mm` nominal line-to-line |
| Stepped back, `4` | `-0.05 mm` | `0.10 mm` | `8.10` / `12.10 mm` | `+0.10 mm` nominal oversize interference |
| Stepped back, `5` | `-0.10 mm` | `0.10 mm` | `8.20` / `12.20 mm` | `+0.20 mm` nominal oversize interference |

### 5-Step Option A Rabbet Test Bar (`1.75 – 2.10 mm` Lip)
Physical print feedback showed segment 1 (`1.85 mm` lip, `0.25 mm` radial clearance) fit well but could still be slightly tighter. The rabbet test bar now tests **5 segments** (`14.0 mm` each) with a `12.0 mm` Lid gauge:

| Back Notches | Base Lip Thickness | Nominal Radial Clearance (in `2.10 mm` Lid pocket) | Notes |
| :---: | :---: | :---: | :--- |
| 1 | `1.85 mm` | `0.25 mm` | Baseline snug fit |
| 2 | `1.80 mm` | `0.30 mm` | Nominal fit |
| 3 | `1.75 mm` | `0.35 mm` | Loose / over-extruding filament |
| 4 | `1.95 mm` | `0.15 mm` | Intermediate tighter step |
| 5 | `2.10 mm` | `0.00 mm` | Zero-clearance line-to-line test |

---

## 2. Support-Free 3-Design Snap-In Feet Test Kit (v2 Redesign)

![Snap-In Feet Test Kit](renders/render_03_feet_test_kit.png)

![Feet Cross-Section Cutaway](renders/render_04_feet_seated_cutaway.png)

### Why the Stepped Pocket Was Replaced
Physical test printing of the original two-step blind pocket (`Ø10.40 × 1.00 mm` cup + `Ø4.40 × 0.90 mm` concentric inner bore) revealed an FDM bridging failure: starting a small concentric hole (`Ø4.40 mm`) in mid-air across an unsupported `Ø10.40 mm` horizontal bridge causes the slicer to lay floating circular loops that sag and obstruct the bore.

The v2 feet kit tests **3 genuinely support-free pocket geometries** with zero mid-air concentric holes:

| Bay (Top-Rim Notches) | Pocket Geometry (`2.40 mm` Base Floor) | 95A TPU Foot (`Feet_Test_TPU_95A.stl`) | Rigid PLA / PETG / ABS Foot (`Feet_Test_Rigid_PLA_PETG_ABS.stl`) |
| :--- | :--- | :--- | :--- |
| **Bay 1 (1 Notch)**<br>*Through-Floor Snap-Hole* | Vertical `Ø5.20 mm` through-hole with `0.40 mm` bottom & `0.30 mm` top chamfers (**zero bridging**) | `Ø10.00 × 2.50 mm` pad + `Ø4.80 mm` neck + `Ø5.70 mm` barbed stud (`0.02 mm` pad clearance) | `Ø10.00 × 2.50 mm` pad + `Ø4.70 mm` neck + `Ø5.50 mm` barbed stud with **`1.10 mm` central split-prong flex kerf** |
| **Bay 2 (2 Notches)**<br>*Tapered Dovetail Cup* | Self-supporting `21.8°` expanding conical undercut (`Ø9.60 mm` mouth → `Ø10.80 mm` at `Z = 1.50 mm`), single flat bridge ceiling (`0.90 mm` solid top skin) | `Ø10.00 × 2.00 mm` lower pad + expanding `Ø9.20 → Ø10.20 mm` taper cone (`0.40 mm` lead-in) | `Ø10.00 × 2.00 mm` lower pad + `Ø9.10 → Ø9.90 mm` taper cone with **4-petal `0.80 mm` orthogonal cross flex kerfs** |
| **Bay 3 (3 Notches)**<br>*Flat Cup / Bumper Seat* | Simple flat-ceiling `Ø10.40 × 1.40 mm` cup + `0.40 mm` bottom entry chamfer (`1.00 mm` solid top skin; also fits standard `Ø10 mm` stick-on silicone bumpers) | `Ø10.10 × 3.30 mm` straight friction plug (`0.40 mm` top chamfer, `0.15 mm` radial / `0.12 mm` axial clearance) | `Ø9.85 × 3.30 mm` straight slip/glue plug (`0.50 mm` top chamfer, `0.275 mm` radial / `0.12 mm` axial clearance) |

---

## 3. VESA 100×100 M4 Adapter Screw Test Kit (Print-Verified)

![VESA 100x100 M4 Screw Test Kit](renders/render_05_vesa_screw_test_kit.png)

- **`VESA_M4_Slot_Width_Gauge.stl`:** Tests M4 shank drop-in across **1 notch (`4.30 mm` / `R = 2.15 mm` — print-verified good fit)**, **2 notches (`4.60 mm`)**, and **3 notches (`5.00 mm`)**, with `15.0 mm` step-out walls (`0.25 mm` radial clearance to `Ø11.50 mm` thumbscrew heads).
- **`VESA_100mm_Dual_Ear_Fit_Jig.stl`:** **Physically verified on a BenQ PD2720U + Ergotron VESA 100×100 plate** — exact `100.00 mm` vertical alignment, clean clearance inside the tapered VESA recess edge, `15.0 mm` step-out exiting proud of the rear casing, and full screw-head clearance past the spine wall and `45°` lower gusset. **Hardware note:** Because the printed ear flange is `3.00 mm` thick (on top of the monitor arm bracket), use longer M4 socket-head cap screws (`M4 × 12–14 mm`, DIN 912 / ISO 4762) instead of short stock thumbscrews.

---

## 4. Flush Dovetail Locking-Pin Calibration Set

![Flush Dovetail Locking-Pin Kit](renders/render_06_flush_dovetail_pin_kit.png)

![Flush Dovetail Pin Centerline Cutaway](renders/render_07_flush_dovetail_pin_cutaway.png)

Tests horizontal blind-socket retention inside canonical Polo-Home sliding dovetails using flush tweezer-grab locking pins (`Params` single source of truth in `build_test_prints.py`):

- **`Coupon_Dovetail_Socket_Set` (`82.0 × 10.4 × 20.0 mm`):** Printed upright on `Z = 0.00 mm` so the horizontal blind bores reproduce real enclosure shell overhang shrinkage. Carries 3 canonical `Y+` wings (`w_wing = 22.0 mm`, `dx = 5.0 mm`, `2.40 mm` stop shelf) over a `45°`-corbeled boss (`5.40 mm` total depth behind the dovetail floor = `4.40 mm` blind bore + `1.00 mm` solid rear backing). Bores are **`Ø2.80 / 3.00 / 3.20 mm`** with `bore_d + 1.00 mm × 1.00 mm` `45°` conical entry funnels (`Z = 11.20 mm`), debossed `2.8` / `3.0` / `3.2` on the top face.
- **`Coupon_Dovetail_Key_Set` (`43.2 × 20.0 × 4.7 mm`):** 3 matching `20.00 mm` keys (`tol_k = 0.40 mm`, `tol_y = 0.30 mm`, `0.80 mm × 45°` bottom lead-in chamfer) printed flat on their `11.20 mm` back face. Each key carries a flush **`4.80 × 8.00 × 2.00 mm`** stadium tweezer pocket (`1.20 mm` solid sidewalls, `2.50 mm` open end-gaps for tweezer jaws) and a **`Ø2.90 / 3.10 / 3.30 mm`** (`socket_bore_d + 0.10 mm`) through-bore with a `45°` entry funnel at the pocket floor (`2.70 mm` remaining key depth), labeled `2.9` / `3.1` / `3.3` on both top and end faces.
- **`Coupon_Tweezer_Pins_11x` (`112.0 × 12.5 × 8.5 mm`):** 11 cap-down pins (`Ø2.00 – Ø3.00 mm` in `0.10 mm` steps, `6.50 mm` shaft below the head = `2.70 mm` key floor + `0.30 mm` dovetail air gap + `3.50 mm` socket engagement with `+0.90 mm` blind bottom headroom). Every pin shares the identical **`4.40 × 3.00 × 2.00 mm`** stadium head (`R = 1.50 mm` ends, `3.00 mm` parallel tweezer faces), a `0.40 mm × 45°` root collar clipped cleanly to the `±1.50 mm` head width, and a `1.20 mm` truncated conical tip (`d_shaft → d_shaft - 1.00 mm`), joined by `0.80 × 0.40 mm` snip-off tabs to a labeled (`2.0`–`3.0`) carrier rail.

---

## 5. Tolerance-Resilient Retention Mechanism Benchmark Suite (Rev 2)

[![Mechanism Plate 1](renders/render_08_mech_plate1_dovetails.png)](renders/render_08_mech_plate1_dovetails.png)
[![Mechanism Plate 2](renders/render_09_mech_plate2_standoffs.png)](renders/render_09_mech_plate2_standoffs.png)

Standalone cross-polymer side-by-side benchmark (`build_mechanism_eval_plates.py` → `Mechanism_Eval_Suite.FCStd`, `Mechanism_Eval_Suite_Assembly.step`, and **32 paired `stl/` + `step/` parts**, updated to **Rev 2** on `2026-12-10` from Generic PLA Print #1 caliper post-mortem) to replace fragile straight friction pins across both **PLA-HW** and **SUNLU ASA** (and future PETG/ABS prints):

- **Critical M2.5 PCB Pass-Through Rule (All S1 / S2 / S3 Pins):** Physical testing confirmed prior `Ø2.60 mm` pins fail to pass cleanly through `Ø2.75 mm` Raspberry Pi / HAT holes. All standoff and locking-plug pins cap the nominal PCB shaft at **`Ø2.40 mm`** (`≤ Ø2.45 mm` max bead on S2) with a **`0.00 mm` clean shoulder step** (`≤ Ø2.48 mm`) and `5.80 mm` shaft length (`1.60 mm` PCB pass-through + `4.20 mm` blind engagement inside `6.00 mm` bores).
- **Mandatory Pre-Export B-Rep Self-Check Assertions:** Every build runs automated B-Rep assertions in `build_mechanism_eval_plates.py` before exporting STLs: wing slot width (`12.00 ± 0.02 mm` floor / `8.00 ± 0.02 mm` mouth across all 6 blocks), key-to-wing flank clearance (`0.0000 mm³` collision, `distToShape ≥ 0.16 mm`), `D1` 3-state bayonet kinematics (`0°` insertion `≥ 0.20 mm`, `0°` head positive stop `≥ 0.35 mm/end`, `90°` deadbolt `≥ 0.65 mm/ear`), and real `Ø2.75 mm` M2.5 FR-4 hole pass-through (`0.0000 mm³` collision, `≥ 0.14 mm` radial clearance).

### Rev 2 Specification & Dimension Table

| Station | Part / Feature | Rev 2 Nominal Geometry (mm) | Notes / Print #1 Fix Applied |
| :--- | :--- | :--- | :--- |
| **Plate 1 Wing Blocks** | `D1/D2/D3_Wing_Base`, `_Wing_Lid` | `12.00 ↔ 8.00` track (`dx = 5.0`), `0.40 × 45°` mouth bevel | Built via `enclosure_primitives.make_dovetail_wing`; front-face `D1/D2/D3` embossed cheek labels |
| **Plate 1 Keys** | `D1`, `D2a`, `D2b`, `D3` Keys | **`11.40 ↔ 7.64`** (`4.70` thick, `0.4000` slope), `0.35 × 45°` bed chamfers | Uniform `0.167 mm` perpendicular flank clearance (`≥ 0.18 mm/flank` X); zero Textured PEI elephant's foot |
| **D1 — Bayonet Cam** ([section](renders/render_10_mech_d1_bayonet_section.png)) | `D1_Key`, `D1_Wing_*`, `D1_CamPin_N1..N3` | **`2.50 × 4.30` (`R = 0.50`)** keyhole + `45°` wall peak, **`Ø5.70 × 1.60`** counterbore, `Ø5.40 × 2.00` teardrop rear cavity + `+0.35` cam ramps; **`1.60` flat pin** (`0.25` bed chamfer), **`5.00` head**, `1.50 × 1.60` shaft, **`3.80` T-lug**, `5.10 / 5.35 / 5.60` necks (`1–3` dots) | Eliminates Rev 1 stadium corner crash; adds `+0.35 mm/end` positive head stop & `0.65 mm/ear` deadbolt lock |
| **D2 — Spring Latch** ([section](renders/render_11_mech_d2_spring_latch_section.png)) | `D2a_Key_SoftDetent`, `D2b_Key_PositiveLock`, `D2_Wing_*` | **Flush `27.58 mm` key** (no T-handle), face-down `7.64` face, **`1.20 mm` beam** (`3.20 × 14.0`, `1.00` U-kerf), **`45°`-gusseted back ramp** → `1.10` nib (`45°` vs `80°` + seesaw push pad), `4.00 × 3.50 × 1.20` wall pocket | Lower PLA insertion force & stronger gusset transition; flush top matches split couplers |
| **D3 — 4.5° Taper Pin** ([section](renders/render_14_mech_d3_s3_taper_section.png)) | `D3_Key`, `D3_TaperPin_M1..M3`, `D3_Wing_*` | **`Ø3.45` key bore**, `4.80 × 8.00 × 2.00` pocket, `4.5°` `Ø3.10 → Ø2.40` teardrop wall bore; **`Ø2.90 → Ø2.25` pin** (`-0.10 / 0.00 / +0.10`, `1–3` dots, `4.40 × 3.00 × 1.60` head) | Widened key bore + `-0.15 mm` horizontal-bore shrinkage pre-compensation |
| **PCB M2.5 Gauge** | `PCB_M25_Hole_Gauge` | `40 × 16 × 1.50` strip with **`Ø2.85 / Ø2.95 / Ø3.05`** holes | Compensated for vertical small-bore shrinkage (+ verify on real `Ø2.75 mm` RPi PCB) |
| **S1 — Trilobular 3-Rib** ([section](renders/render_12_mech_s1_trilobular_section.png)) | `S1_Base_Bar`, `S1_Standoff_1..3`, `S1_Plug` | `Ø3.20` bore, 3 `120°` ribs at **`Ø2.30 / Ø2.40 / Ø2.50` inscribed** (`1.20` root → `0.60` rounded crest, `45°` bevel); `Ø2.40 → Ø2.10 → Ø1.30` taper pin (`5.80` L, `0.00` step) | Shifted `+0.15 mm` wider for vertical small-bore shrinkage; crest burnish absorbs drift |
| **S2 — 3-Jaw Collet** ([section](renders/render_13_mech_s2_collet_section.png)) | `S2_Base_Bar`, `S2_Standoff_1..3`, `S2_Plug` | `0.70 × 4.50` slots + `Ø0.90` teardrop relief holes, **`Ø2.35 / Ø2.45 / Ø2.55` throats** with **`45°` cones both sides**, `Ø2.65` cavity; `Ø2.20` core / `Ø2.45` bead pin (`5.80` L) | Shifted `+0.15 mm` wider + zero internal overhangs prevents Z-layer petal cracking in PLA |
| **S3 — Stepped + Taper** ([section](renders/render_14_mech_d3_s3_taper_section.png)) | `S3_Base_Bar`, `S3_Standoff`, `S3_Plug_1..3` | `Ø3.00` loose base bore, `Ø2.40 → Ø2.00` standoff pin; **`4.0°` `Ø2.60 → Ø2.00` top socket** + **`Ø2.25 / Ø2.35 / Ø2.45` top OD** taper plugs (`1–3` dots) | Shifted `+0.15 mm` socket + tuned plugs so cap seats flush without lifting `+1.8 mm` proud |

### Dual Bambu Studio X1C `.3mf` Projects & Physical Evaluation Checklist
Generated via `build_mechanism_eval_3mf.py` (`256 × 256 mm` Textured PEI, `0.40 mm` nozzle, `0.20 mm` layer height, Arachne, `0.60 mm` Spiral Lift Z-hop, slow Z-range modifiers on vertical pins/standoffs):
- **`Mechanism_Eval_Plate_PLA_Test.3mf`:** Standard **PLA-HW** X1C profile (`210 / 205 °C` nozzle, `55 °C` bed, `100%` part fan, `50 / 45%` Aux fan; Plate 1 ~`27.3 g` / ~`54 min`, Plate 2 ~`9.8 g` / ~`28 min`).
- **`Mechanism_Eval_Plate_Engineering_ASA.3mf`:** **2026-12-08 SUNLU ASA** baseline (`262 °C` nozzle, `100 °C` bed, `0%` Aux fan, `10–20%` part fan, `14 mm³/s` max volumetric speed, `5.0 / 8.0 mm` outer brims; Plate 1 ~`23.9 g` / ~`62 min`, Plate 2 ~`8.8 g` / ~`32 min`). **Printer prep:** dry SUNLU ASA 8–12 h at `70 °C` (`≤ 20% RH`), heatsoak `100 °C` bed for 15–20 min (~`45–50 °C` chamber), and allow natural cooldown `< 45 °C` before flexing parts off PEI.
- **Physical Scoring Order:**
  1. Drop every `S1` / `S2` / `S3` pin through **`PCB_M25_Hole_Gauge` (`Ø2.85 / 2.95 / 3.05 mm`)** and a real `Ø2.75 mm` Raspberry Pi FR-4 PCB — confirm effortless drop-through and flush shoulder seating.
  2. Assemble each standoff stack (`#1–#3`) with a `1.5–1.6 mm` PCB / gauge and score insertion smoothness, axial pull-out grip, and cracking (especially `S2` petals in PLA vs ASA).
  3. Slide each dovetail key (`D1`, `D2a`, `D2b`, `D3`) onto its Base+Lid wing block, test axial pull-out locking on `D1` (`N1–N3` `0°` drop-in, positive head stop, `90°` quarter-turn feel), `D2a` tool-free detent vs `D2b` push-release pad, and `D3` (`M1–M3` flush seating), and inspect flushness for dual split couplers.

```bash
python scripts/freecad_runner.py run --script build_mechanism_eval_plates.py
python scripts/freecad_runner.py run --script scripts/verify_enclosure.py -- check \
  --fcstd Mechanism_Eval_Suite.FCStd --pairs-json verify_mech_pairs.json \
  --min-clearance-json verify_mech_clearance.json --stl-dir stl --step-dir step \
  --output verification_report_mechanism_eval.json
python scripts/freecad_runner.py run --script render_mechanism_eval.py
python build_mechanism_eval_3mf.py
```

---

## 6. Locked Rev 3 Confirmation Plate (`D1` Bayonet Cam + `Hardened S2` Collet)

[![Rev 3 D1 + Hardened S2 Plate](renders/render_15_d1_s2_final_plate.png)](renders/render_15_d1_s2_final_plate.png)
[![Hardened S2 Collet Cross-Section](renders/render_16_hardened_s2_collet_section.png)](renders/render_16_hardened_s2_collet_section.png)
[![Rev 3 D1 Bayonet Cross-Section](renders/render_17_d1_bayonet_final_section.png)](renders/render_17_d1_bayonet_final_section.png)

Compact ~30-minute confirmation plate (`build_d1_s2_final_coupon.py` → `Coupon_D1_S2_Final_Standard.FCStd`, `Coupon_D1_S2_Final_Standard_Assembly.step`, and **7 paired `stl/` + `step/` parts**) validating the locked **2026-12-10 Rev 3 Cross-Polymer Standard** (`D1` Bayonet Cam + `Hardened S2` 3-Jaw Compliant Collet directly from `enclosure_primitives.py`) across both **PLA-HW** and **SUNLU ASA** before migrating full enclosure repositories:

| Part Stem (`stl/` + `step/`) | BBox (`dx × dy × dz` mm) | `.3mf` Qty | Locked Rev 3 Geometry & Purpose |
| :--- | :--- | :---: | :--- |
| `Final_D1_Wing_Base` | `26.0 × 23.35 × 15.0` | `1×` | Upright mini-Base (`12.00 ↔ 8.00 mm` track via `make_dovetail_wing(..., mouth_bevel=0.40)`) + `45°` corbel D1 bayonet socket (`Ø5.40` teardrop turn cavity, `2.50 × 4.30` `R=0.50` keyhole, `+0.35` cam ramps) |
| `Final_D1_Wing_Lid` | `26.0 × 23.35 × 15.0` | `1×` | Roof-down mini-Lid (`ZMin = 0.00 mm`) completing the 2-piece axial pull-out split block |
| `Final_D1_Key` | `11.2 × 27.58 × 4.7` | `1×` | Flat-printed `11.40 ↔ 7.64 mm` nominal slope-matched key (`0.35 mm × 45°` bed-edge chamfers, `Ø5.70 × 1.60` counterbore, `2.50 × 4.30` keyholes) |
| `Final_D1_CamPin` | `5.0 × 8.7 × 1.6` | `4×` | Flat-printed `1.60 mm` bayonet cam pin (`N3 = 5.60 mm` locked neck, `5.00 mm` bar head, `3.80 mm` T-lug, `0.25 mm` bed chamfers; 2 active + 2 spares) |
| `Final_S2_Base_2Post` | `65.0 × 14.0 × 8.4` | `1×` | Dual `Ø6.40 mm` Hardened S2 pedestal bar at exact **`49.00 mm` Raspberry Pi M2.5 hole pitch** (allows real RPi / HAT PCB drop-test across both posts simultaneously) |
| `Final_S2_Standoff_15mm` | `6.0 × 6.0 × 20.8` | `4×` | Socket-down `15.00 mm` Hardened S2 collet (`0.60 × 4.80 mm` slots, `Ø1.10 mm` relief holes, `Ø3.45 × 0.50` funnel, `0.35 mm` outer chamfer, `Ø2.45` throat, `Ø2.75` cavity) + universal **`Ø2.20 / Ø2.45 mm` beaded pin** |
| `Final_S2_Locking_Plug` | `5.6 × 5.6 × 7.8` | `4×` | Cap-down `Ø5.60 × 2.00 mm` top locking plug + universal **`Ø2.20 / Ø2.45 mm` beaded pin** (`0.00 mm` shoulder step, `1.20 mm` conical tip `Ø2.20 → Ø1.30`) |

### Dual Single-Plate `.3mf` Projects (`build_d1_s2_final_3mf.py`)
- **`Coupon_D1_S2_Final_PLA.3mf`:** Single-plate X1C **PLA-HW** confirmation (`16` instances, ~`13.3 g` / ~`29.9 min`; `8 mm` outer brims @ `0.10 mm` gap on standoffs/plugs, slow `Z` height-range modifiers, `0.60 mm` Spiral Z-hop, Arachne).
- **`Coupon_D1_S2_Final_SUNLU_ASA.3mf`:** Single-plate X1C **SUNLU ASA** confirmation (`16` instances, ~`11.8 g` / ~`34.0 min`; `262 °C` nozzle, `100 °C` bed, `0%` Aux fan, `10%` part fan, `14 mm³/s` max volumetric speed, `5 mm` / `8 mm` outer brims @ `0.10 mm` gap).

```bash
python scripts/freecad_runner.py run --script build_d1_s2_final_coupon.py
python scripts/freecad_runner.py run --script scripts/verify_enclosure.py -- check \
  --fcstd Coupon_D1_S2_Final_Standard.FCStd --pairs-json verify_final_d1_s2_pairs.json \
  --min-clearance-json verify_final_d1_s2_clearance.json --stl-dir stl --step-dir step \
  --output verification_report_d1_s2_final.json
python scripts/freecad_runner.py run --script render_d1_s2_final.py
python build_d1_s2_final_3mf.py
```

---

## Verification Summary (`verification_report.json`)

Verified via `verify_enclosure.py check` after the final build:
- **Manifold Errors:** `0` (`is_closed = true`, `is_valid = true` on all 11 printable plates and 24 verification solids)
- **Boolean Collisions:** `0` (`0.0000 mm³` across all 6 docked feet, 3 docked M4 thumbscrews, 8 docked positive-clearance male dovetail stubs, 3 docked flush keys, and 3 docked flush pins)
- **Bed-Adhesion Flatness:** All 11 printable `.stl` models rest flush at `ZMin = 0.0000 mm`
- **Minimum Clearances:** Bay 1 & Bay 2 docked feet `0.0200 mm` (`≥ 0.02 mm`); Bay 3 docked feet `0.1200 mm` (`≥ 0.02 mm`); M4 thumbscrew shanks/heads `0.1500 mm` (`≥ 0.14 mm`); 8 docked male dovetail stubs (`11.20–11.90 mm`) `0.2600 / 0.2228 / 0.1857 / 0.1578 / 0.1300 / 0.1000 / 0.0557 / 0.0093 mm` (`≥ 0.25 / 0.21 / 0.18 / 0.15 / 0.12 / 0.095 / 0.05 / 0.008 mm`); 3 docked flush keys vs socket block `0.0200 mm` (`≥ 0.02 mm`); 3 docked flush pins (`Ø2.30 / 2.50 / 2.70 mm`) vs socket block `0.2500 mm` (`≥ 0.24 mm`) and vs key pocket floor `0.0200 mm` (`≥ 0.015 mm`)
- **Floor Skin Integrity:** `0.0000 mm³` missing above Bay 2 (`Z = 1.52..2.40 mm`, `r = 4.00 mm`) and Bay 3 (`Z = 1.42..2.40 mm`, `r = 4.00 mm`) of `Feet_Pocket_Test_Block`
- **STL ↔ STEP Parity:** `11/11` baseline plates (`isValid() = true`, `Volume > 0`, bounding-box delta `≤ 0.05 mm`).

### Mechanism Eval (`verification_report_mechanism_eval.json`) & Rev 3 Confirmation (`verification_report_d1_s2_final.json`)
- **Rev 2 Mechanism Eval Suite:** `0` manifold errors, `0` unintended collisions across `29` verified docked pairs, `0` clearance errors (`14/14` min-clearance checks passed), `43/43` STL ↔ STEP parity passed (`≤ 0.05 mm`), plus `16/16` pre-export B-Rep assertions (`WingSlot`, `KeyWing`, `D1` 3-state kinematics, and real `Ø2.75 mm` M2.5 PCB drop-through).
- **Rev 3 Locked Confirmation Plate:** `0` manifold errors, `0` unintended collisions across `19` verified docked pairs, `0` flatness errors, `0` clearance errors, `0` conical-feature errors, **`50/50` STL ↔ STEP parity passed** (`≤ 0.0018 mm` delta across the 7 `Final_*` parts), plus `9/9` pre-export B-Rep assertions across `1.60 mm` and `1.40 mm` M2.5 PCBs at both `49.00 mm` RPi pitch pedestals.

## Regenerate, Verify & Render

Shared FreeCAD runner, primitives, verifier, and renderer scripts are vendored in `scripts/` from [enclosure-cad-tools](https://github.com/Plopli/enclosure-cad-tools) (requires Python 3.10+ and FreeCAD 1.0+):

```bash
python scripts/freecad_runner.py run --script build_test_prints.py
python scripts/freecad_runner.py run --script scripts/verify_enclosure.py -- check \
  --fcstd Enclosure_Test_Prints.FCStd \
  --pairs-json verify_pairs.json \
  --min-clearance-json verify_clearance.json \
  --post-integrity-json verify_post_integrity.json \
  --stl-dir stl --step-dir step \
  --output verification_report.json
python scripts/freecad_runner.py run --script render_test_prints.py
```

## Related Enclosure Repositories

These calibration coupons target the **Plopli SBC Enclosure** family:
- **[rpi5-p33-wittypi5-enclosure](https://github.com/Plopli/rpi5-p33-wittypi5-enclosure)** — Raspberry Pi 5 + 52Pi P33 + Witty Pi 5 (uses `Pin_Socket_Fit_Test_Coupon.stl`, `Example_Test_Set_Single_Stack.stl`, and snap-in feet).
- **[rpi5-p33-monitor-mount-enclosure](https://github.com/Plopli/rpi5-p33-monitor-mount-enclosure)** — Raspberry Pi 5 + 52Pi P33 + BenQ PD2720U VESA 100×100 dock (uses `Combined_Enclosure_Fit_Test_Coupon.stl`, VESA M4 screw test kit, and snap-in feet).
- **[bpi-r4-enclosure](https://github.com/Plopli/bpi-r4-enclosure)** — Banana Pi BPI-R4 V1.1 router enclosure (uses snap-in feet and pin/bore clearances).

## AI-Assisted Creation

The artifacts in this repository (parametric CAD scripts, 3D models, STL/STEP exports, verification scripts, renders, and documentation) were created using AI — specifically **Antigravity** with **Gemini** — under human direction and review.

## License & Support

Copyright © 2026 **Plopli**

This test-print library (CAD models, STLs, renders, and generation scripts) is licensed under the **[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)](LICENSE)** license:

- **Free for personal use & non-commercial remixes:** You may download, 3D-print, modify, and share derivatives for non-commercial purposes, provided you give appropriate credit to **Plopli** and distribute any derivatives under the same **CC BY-NC-SA 4.0** license.
- **Commercial licensing:** Commercial reproduction, sales of prints/kits/files, or commercial adaptations are **not** permitted under this license. Companies or individuals interested in a paid commercial license (with attribution) are welcome to contact [@Plopli](https://github.com/Plopli) on GitHub.
- **Support the project:** These designs are shared free of charge. If you print them and find them useful, you can support future enclosure designs and test prints via [GitHub Sponsors](https://github.com/sponsors/Plopli) or [Ko-fi](https://ko-fi.com/plopli).

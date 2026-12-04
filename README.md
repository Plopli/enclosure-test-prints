# SBC Enclosure Fit-Test Print Library

Standalone library of quick-printing, 100% support-free calibration coupons for verifying FDM tolerances across the **Plopli SBC Enclosure** family before committing to multi-hour full-shell prints.

---

## Included Test Prints (`stl/` + `step/`)

All 11 printable plates rest flat at `Z = 0.00 mm` with zero supports required and ship as paired `stl/<name>.stl` (`0.08 mm` mesh) and `step/<name>.step` (exact B-Rep, mm) files alongside the AP214 `Enclosure_Test_Prints_Assembly.step` reference:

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

Physical print testing on a `0.40 mm` FDM nozzle locked the **PLA-HW** production profile (`2026-12-04`, default `material_profile="pla_hw"` in `enclosure_primitives.py`). **Engineering Polymers (PETG / ABS / ASA — `material_profile="engineering_polymer"`) remain untested / pending fit-test**, so all multi-diameter sweep coupons in this repository are preserved intact for future filament calibration.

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

## Verification Summary (`verification_report.json`)

Verified via `verify_enclosure.py check` after the final build:
- **Manifold Errors:** `0` (`is_closed = true`, `is_valid = true` on all 11 printable plates and 24 verification solids)
- **Boolean Collisions:** `0` (`0.0000 mm³` across all 6 docked feet, 3 docked M4 thumbscrews, 8 docked positive-clearance male dovetail stubs, 3 docked flush keys, and 3 docked flush pins)
- **Bed-Adhesion Flatness:** All 11 printable `.stl` models rest flush at `ZMin = 0.0000 mm`
- **Minimum Clearances:** Bay 1 & Bay 2 docked feet `0.0200 mm` (`≥ 0.02 mm`); Bay 3 docked feet `0.1200 mm` (`≥ 0.02 mm`); M4 thumbscrew shanks/heads `0.1500 mm` (`≥ 0.14 mm`); 8 docked male dovetail stubs (`11.20–11.90 mm`) `0.2600 / 0.2228 / 0.1857 / 0.1578 / 0.1300 / 0.1000 / 0.0557 / 0.0093 mm` (`≥ 0.25 / 0.21 / 0.18 / 0.15 / 0.12 / 0.095 / 0.05 / 0.008 mm`); 3 docked flush keys vs socket block `0.0200 mm` (`≥ 0.02 mm`); 3 docked flush pins (`Ø2.30 / 2.50 / 2.70 mm`) vs socket block `0.2500 mm` (`≥ 0.24 mm`) and vs key pocket floor `0.0200 mm` (`≥ 0.015 mm`)
- **Floor Skin Integrity:** `0.0000 mm³` missing above Bay 2 (`Z = 1.52..2.40 mm`, `r = 4.00 mm`) and Bay 3 (`Z = 1.42..2.40 mm`, `r = 4.00 mm`) of `Feet_Pocket_Test_Block`
- **STL ↔ STEP Parity:** `11/11` paired `stl/` + `step/` files (`isValid() = true`, `Volume > 0`, bounding-box delta `≤ 0.05 mm` across all plates)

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

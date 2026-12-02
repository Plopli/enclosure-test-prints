# SBC Enclosure Fit-Test Print Library

Standalone library of quick-printing, 100% support-free calibration coupons for verifying FDM tolerances across the **Plopli SBC Enclosure** family before committing to multi-hour full-shell prints.

---

## Included Test Prints (`stl/` + `step/`)

All 8 printable plates rest flat at `Z = 0.00 mm` with zero supports required and ship as paired `stl/<name>.stl` (`0.08 mm` mesh) and `step/<name>.step` (exact B-Rep, mm) files alongside the AP214 `Enclosure_Test_Prints_Assembly.step` reference:

| Part Stem (`stl/<name>.stl` + `step/<name>.step`) | Dimensions (mm) | Material | Purpose & Features Tested |
| :--- | :--- | :--- | :--- |
| `Pin_Socket_Fit_Test_Coupon` | `49.7 × 29.2 × 7.6` | PETG / ABS / ASA | **v2 Extended Pin/Socket Coupon:** 3 marked female sockets (`Ø2.80 / 3.00 / 3.20 mm` with `45°` lead-in funnels) + **6 marked male pins (`Ø2.00 / 2.10 / 2.20 / 2.30 / 2.40 / 2.50 mm`**, 1–6 radial notches). |
| `Example_Test_Set_Single_Stack` | `36.8 × 14.0 × 20.7` | PETG / ABS / ASA | **Single-Stack Test Set:** 1-column Female-Base stacking assembly (`14 × 14 mm` Base pedestal tile + `15.00 mm` stacking standoff + top flanged Locking Plug). |
| `Combined_Enclosure_Fit_Test_Coupon` | `86.0 × 41.2 × 15.0` | PETG / ABS / ASA | **v2 Combined Coupon:** **5-step Option A rabbet bar (`1.85 / 1.80 / 1.75 / 1.95 / 2.10 mm` lips**, `0.25..0.00 mm` clearance, 1–5 notches) + `12 mm` inverted Lid gauge + 6-pin/3-bore strip + `15 mm` `Y-` dovetail wing & male rail stub. |
| `Feet_Pocket_Test_Block` | `56.0 × 22.0 × 4.8` | PETG / ABS / ASA | **v2 Support-Free 3-Bay Floor Block:** `2.40 mm` Base floor panel printed bottom-down testing 3 bridge-safe foot pocket designs (1–3 top-rim notches). |
| `Feet_Test_TPU_95A` | `40.05 × 10.2 × 6.45` | **95A TPU** | **v2 TPU Feet (3 designs):** Bay 1 through-floor barbed snap stud, Bay 2 tapered dovetail snap plug, Bay 3 straight friction plug (1–3 radial rim notches). |
| `Feet_Test_Rigid_PLA_PETG_ABS` | `39.93 × 10.0 × 6.45` | **PLA / PETG / ABS / ASA** | **v2 Rigid Feet (3 designs):** Bay 1 split-prong through-floor clip, Bay 2 4-petal cross-slotted dovetail plug, Bay 3 straight slip/glue plug (1–3 radial rim notches). |
| `VESA_M4_Slot_Width_Gauge` | `54.0 × 15.0 × 14.0` | PETG / ABS / ASA | **VESA M4 Width Gauge:** 3-bay M4 thumbscrew U-slot gauge (`4.30 / 4.60 / 5.00 mm`, i.e. `R = 2.15 / 2.30 / 2.50 mm`) with `15.0 mm` step-out walls (`6.00 mm` screw-to-wall offset). |
| `VESA_100mm_Dual_Ear_Fit_Jig` | `114.0 × 18.0 × 15.0` | PETG / ABS / ASA | **VESA 100 mm Dual-Ear Jig:** 1:1 BenQ PD2720U `100.00 mm` pitch dual-ear spine + **`4.30 mm`** U-slots + `45°` lower gusset + `15.0 mm` step-out wall. |

---

## Print-Verified Golden Tolerances (Locked Across Enclosures)

Physical print testing on a `0.40 mm` FDM nozzle confirmed highly consistent shrinkage across all four enclosure interfaces (**`0.15 mm` linear clearance per flat wall**; **`0.25 mm` radial / `+0.50 mm` diametral clearance on circular bores**):

| Interface | Print-Verified Winner | Nominal Clearance | Notes |
| :--- | :--- | :--- | :--- |
| **Pin & Female Socket** | **4-notch pin (`R = 1.15`, `Ø2.30 mm`) in 1-notch socket (`R = 1.40`, `Ø2.80 mm`)** | `0.25 mm` radial (`+0.50 mm` dia.) | Snug, zero-wobble slip-fit; `R = 1.35 mm` collar stays `< Ø2.75 mm` M2.5 PCB hole |
| **Option A Rabbet Seam** | **4-notch Base lip (`1.95 mm`) in `2.10 mm` Lid pocket** | `0.15 mm` per wall | Positive shell interlock with `0.80 mm × 45°` top mating chamfer |
| **VESA 100×100 M4 U-Slot** | **1-notch slot (`4.30 mm` / `R = 2.15 mm`)** | `0.15 mm` per flank over M4 (`Ø4.00 mm`) | Dual-ear `100.00 mm` jig physically verified on BenQ PD2720U + Ergotron plate with `M4 × 12–14 mm` socket-head cap screws |
| **Through-Floor Snap-In Feet** | **Bay 1 (`Ø5.20 mm` through-hole) + Rigid Split-Prong Clip** | `0.25 mm` radial (`Ø4.70` neck, `1.10 mm` kerf) | Zero mid-air bridging; clean tool-free snap retention in both rigid & 95A TPU |

---

## 1. Pin/Socket & Combined Rabbet/Dovetail Coupons (v2 Calibration)

![Pin/Socket Coupon and Single-Stack Test Set](renders/render_01_pin_socket_and_stack.png)

![Combined Rabbet, Pin/Socket, and Dovetail Coupon](renders/render_02_combined_enclosure_coupon.png)

### Extended Pin Range (`1.00 – 1.25 mm` Radii)
Physical prototype testing showed `R = 1.05 mm` (`Ø2.10 mm`) inside `R = 1.40 mm` (`Ø2.80 mm`) remained loose. Both `Pin_Socket_Fit_Test_Coupon.stl` and `Combined_Enclosure_Fit_Test_Coupon.stl` keep the `R = 1.40 / 1.50 / 1.60 mm` (`Ø2.80 / 3.00 / 3.20 mm`) female bores while extending the test pins from 2 to **6 marked pins** (`1..6` radial cap notches on `R = 3.20 mm` grip caps):

| Pin Notches | Pin Radius (`R`) | Pin Diameter (`Ø`) | Root Collar (`R`) | Diametral Clearance in `Ø2.80` / `Ø3.00` |
| :---: | :---: | :---: | :---: | :---: |
| 1 | `1.00 mm` | `Ø2.00 mm` | `1.20 mm` | `+0.80 mm` / `+1.00 mm` |
| 2 | `1.05 mm` | `Ø2.10 mm` | `1.25 mm` | `+0.70 mm` / `+0.90 mm` |
| 3 | `1.10 mm` | `Ø2.20 mm` | `1.30 mm` | `+0.60 mm` / `+0.80 mm` |
| 4 | `1.15 mm` | `Ø2.30 mm` | `1.35 mm` | `+0.50 mm` / `+0.70 mm` |
| 5 | `1.20 mm` | `Ø2.40 mm` | `1.35 mm` | `+0.40 mm` / `+0.60 mm` |
| 6 | `1.25 mm` | `Ø2.50 mm` | `1.35 mm` | `+0.30 mm` / `+0.50 mm` |

*(Note: All root collars stay strictly `≤ 1.35 mm < 1.375 mm` so pins still clear standard `Ø2.75 mm` M2.5 PCB mounting holes.)*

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

## Verification Summary (`verification_report.json`)

Verified via `verify_enclosure.py check` after the final build:
- **Manifold Errors:** `0` (`is_closed = true`, `is_valid = true` on all 8 printable plates and 9 docked verification solids)
- **Boolean Collisions:** `0` (`0.0000 mm³` across all 6 docked feet and 3 docked M4 thumbscrews)
- **Bed-Adhesion Flatness:** All 8 printable `.stl` models rest flush at `ZMin = 0.0000 mm`
- **Minimum Clearances:** Bay 1 & Bay 2 docked feet `0.0200 mm` (`≥ 0.02 mm`); Bay 3 docked feet `0.1200 mm` (`≥ 0.02 mm`); M4 thumbscrew shanks/heads `0.1500 mm` (`≥ 0.14 mm`)
- **Floor Skin Integrity:** `0.0000 mm³` missing above Bay 2 (`Z = 1.52..2.40 mm`, `r = 4.00 mm`) and Bay 3 (`Z = 1.42..2.40 mm`, `r = 4.00 mm`) of `Feet_Pocket_Test_Block`
- **STL ↔ STEP Parity:** `8/8` paired `stl/` + `step/` files (`isValid() = true`, `Volume > 0`, bounding-box delta `≤ 0.05 mm` across all plates)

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

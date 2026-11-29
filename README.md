# SBC Enclosure Fit-Test Print Library

Standalone library of quick-printing, 100% support-free calibration coupons for verifying FDM tolerances across the **Polo-Home SBC Enclosure** family before committing to multi-hour full-shell prints.

---

## Included Test Prints (`stl/`)

All 8 `.stl` plates rest flat at `Z = 0.00 mm` with zero supports required.

| STL File | Dimensions (mm) | Material | Purpose & Features Tested |
| :--- | :--- | :--- | :--- |
| `stl/Pin_Socket_Fit_Test_Coupon.stl` | `46.0 × 28.8 × 7.6` | PETG / ABS / ASA | **Existing #1a:** 3 marked female sockets (`Ø2.80 / 3.00 / 3.20 mm` with `45°` lead-in funnels) + 2 marked male pins (`Ø2.00 / 2.10 mm`, `5.60 mm` total height). |
| `stl/Example_Test_Set_Single_Stack.stl` | `36.8 × 14.0 × 20.7` | PETG / ABS / ASA | **Existing #1b:** Full 1-column Female-Base stacking assembly (`14 × 14 mm` Base pedestal tile + `15.00 mm` stacking standoff + top flanged Locking Plug). |
| `stl/Combined_Enclosure_Fit_Test_Coupon.stl` | `76.0 × 40.8 × 15.0` | PETG / ABS / ASA | **Existing #2:** Option A segmented rabbet seam test bar (`0.25 / 0.30 / 0.35 mm` radial clearance, 1–3 notches) + inverted Lid gauge + Pin/Socket strip + `15 mm` `Y-` dovetail wing & male rail stub. |
| `stl/Feet_Pocket_Test_Block.stl` | `56.0 × 22.0 × 4.8` | PETG / ABS / ASA | **NEW #3a:** `2.40 mm` thick Base floor test block printed bottom-down with 3 underside foot pockets (1–3 rim notches). |
| `stl/Feet_Test_TPU_95A.stl` | `37.98 × 10.1 × 3.8` | **95A TPU** | **NEW #3b:** 3 marked flexible snap-in feet (Tight / Nominal / Loose) sized for `2.40 mm` Base floor pockets. |
| `stl/Feet_Test_Rigid_PLA_PETG_ABS.stl` | `51.85 × 9.9 × 3.8` | **PLA / PETG / ABS / ASA** | **NEW #3c:** 4 marked rigid feet (3 solid press/glue variants + 1 tool-free split-peg flex variant). |
| `stl/VESA_M4_Slot_Width_Gauge.stl` | `54.0 × 15.0 × 14.0` | PETG / ABS / ASA | **NEW #4a:** 3-bay M4 thumbscrew U-slot width gauge (`4.30 / 4.60 / 5.00 mm`) with `15.0 mm` monitor recess step-out walls (`6.00 mm` screw-to-wall offset). |
| `stl/VESA_100mm_Dual_Ear_Fit_Jig.stl` | `114.0 × 18.0 × 15.0` | PETG / ABS / ASA | **NEW #4b:** 1:1 BenQ PD2720U `100.00 mm` pitch dual-ear spine + `4.60 mm` U-slots + `45°` lower gusset + `15.0 mm` step-out wall. |

---

## 1. Existing Library Test Prints (#1 & #2)

![Pin/Socket Coupon and Single-Stack Test Set](renders/render_01_pin_socket_and_stack.png)

![Combined Rabbet, Pin/Socket, and Dovetail Coupon](renders/render_02_combined_enclosure_coupon.png)

- **Pin / Socket Fit Coupon (`Pin_Socket_Fit_Test_Coupon.stl`)** & **Single-Stack Test Set (`Example_Test_Set_Single_Stack.stl`)**: Originated in `RPi5_P33_WittyPi5_Enclosure` (and `Rock5B_Enclosure`) to dial in the `Ø2.10 mm` pin into `Ø3.00 mm` female bore (`+0.90 mm` diametral slip-fit) and `Ø4.00 × 1.00 mm` `45°` funnel before printing full `Base`/`Mid`/`Lid` shells.
- **Combined Fit Coupon (`Combined_Enclosure_Fit_Test_Coupon.stl`)**: Originated in `RPi5_P33_MonitorMount_Enclosure` to validate the **Option A** thickened rabbet seam (`0.25 / 0.30 / 0.35 mm`), pin/socket bore, and `Y-` vertical dovetail rail in a single ~15-minute plate.

---

## 2. NEW Snap-In Feet Test Kit (#3a, #3b, #3c)

![Snap-In Feet Test Kit](renders/render_03_feet_test_kit.png)

![Feet Cross-Section Cutaway](renders/render_04_feet_seated_cutaway.png)

### Key Design Fix: Corrected `0.80 mm` Peg Height for `2.40 mm` Base Floors

In `enclosure_primitives.py` (`make_tpu_foot_and_cutter`), the canonical enclosure pocket cuts a `Ø10.40 × 1.00 mm` cup and a `Ø4.40 mm` peg bore reaching `1.90 mm` above the bottom (`0.90 mm` above the `1.00 mm` cup ceiling, leaving `0.50 mm` solid top floor skin). Because the original foot solid in `make_tpu_foot_and_cutter` used a `2.00 mm` tall peg (`1.50 mm` shaft + `0.50 mm` barb), it exceeded the `0.90 mm` peg bore by `1.10 mm` when seated flush in the cup.

Both `enclosure_primitives.py` (along with the enclosure repositories' `stl/TPU_Feet_Plate_4x.stl` plates) and all feet in this test kit now use the calibrated **`0.80 mm` peg** (`0.45 mm` straight shaft + `0.35 mm` conical lead-in tip) above a `3.00 mm` pad (`0.40 mm` top chamfer for TPU, `0.50 mm` for rigid plastics), seating flush inside `2.40 mm` enclosure floor pockets with **`0.02 mm` axial clearance** under the cup ceiling, **`0.12 mm` axial clearance** under the peg bore ceiling, and **`0.0000 mm³` missing floor skin** (`0.50 mm` intact skin).

### `Feet_Pocket_Test_Block.stl` (Print Floor-Down in Shell Material)

| Pocket (Front Notches) | Cup Bore | Peg Bore | Bottom Entry Chamfer | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **1 Notch** (`X = 11 mm`) | `Ø10.40 × 1.00 mm` | `Ø4.40 × 0.90 mm` | None (`0.00 mm`) | Exact 1:1 match to current enclosure `Base` STLs |
| **2 Notches** (`X = 28 mm`) | `Ø10.40 × 1.00 mm` | `Ø4.40 × 0.90 mm` | `0.40 mm × 45°` | Tests elephant's-foot relief on first layer |
| **3 Notches** (`X = 45 mm`) | `Ø10.80 × 1.00 mm` | `Ø4.80 × 0.90 mm` | `0.40 mm × 45°` | Relaxed pocket for high-flow / over-extruding filaments |

### Why Rigid PLA / PETG / ABS / ASA Feet Need Different Tolerances than 95A TPU

Unlike **95A TPU**, rigid plastics do not compress elastically into a press-fit interference cup and ABS/ASA also shrink ~0.4–0.8% on cooling. Rigid feet therefore require **wider diametral clearance** (`0.60–0.75 mm` on the cup vs. `0.30–0.40 mm` for TPU), a **`0.50 mm` top chamfer** to clear first-layer pocket elephant's foot, and either a drop of CA/silicone adhesive on solid pegs or a **central `0.80 mm` split flex slot** for tool-free snap retention:

| STL & Variant | Rim Notches | Pad OD (Cup Clearance in `Ø10.40`) | Peg OD (Bore Clearance in `Ø4.40`) | Geometry / Retention Notes |
| :--- | :--- | :--- | :--- | :--- |
| **95A TPU — Tight** | 1 | `Ø10.10 mm` (`0.30 mm` dia.) | `Ø4.20 mm` (`0.20 mm` dia.) | Firm dry press-fit in well-tuned TPU |
| **95A TPU — Nominal ★** | 2 | `Ø10.00 mm` (`0.40 mm` dia.) | `Ø4.10 mm` (`0.30 mm` dia.) | Recommended 95A TPU baseline |
| **95A TPU — Loose** | 3 | `Ø9.85 mm` (`0.55 mm` dia.) | `Ø3.95 mm` (`0.45 mm` dia.) | For slightly over-extruding TPU |
| **Rigid — Snug Solid** | 1 | `Ø9.90 mm` (`0.50 mm` dia.) | `Ø3.95 mm` (`0.45 mm` dia.) | Light friction fit in PLA/PETG |
| **Rigid — Nominal Solid ★** | 2 | `Ø9.80 mm` (`0.60 mm` dia.) | `Ø3.85 mm` (`0.55 mm` dia.) | Recommended for PLA/PETG/ABS + drop of CA/silicone |
| **Rigid — Loose Solid** | 3 | `Ø9.65 mm` (`0.75 mm` dia.) | `Ø3.70 mm` (`0.70 mm` dia.) | Easy drop-in + adhesive for high-shrink ABS/ASA |
| **Rigid — Split-Peg Flex ★** | 4 | `Ø9.80 mm` (`0.60 mm` dia.) | `Ø4.10 mm` (`0.30 mm` dia.) | `0.80 mm` center kerf (`1.20 mm` into pad); tool-free snap in PETG/ABS/ASA |

---

## 3. NEW VESA 100×100 M4 Adapter Screw Test Kit (#4a & #4b)

![VESA 100x100 M4 Screw Test Kit](renders/render_05_vesa_screw_test_kit.png)

- **`VESA_M4_Slot_Width_Gauge.stl`:** Tests M4 thumbscrew shank drop-in clearance across **1 notch (`4.30 mm`)**, **2 notches (`4.60 mm`, canonical BenQ/Ergotron default)**, and **3 notches (`5.00 mm`)**, while checking that the thumbscrew head (`Ø11.50 mm`) clears the `15.0 mm` recess step-out wall (`6.00 mm` from screw centerline to wall face = `0.25 mm` radial clearance).
- **`VESA_100mm_Dual_Ear_Fit_Jig.stl`:** Tests true **`100.00 mm` VESA vertical pitch** across both top and bottom `4.60 mm` U-slots simultaneously, plus the `15.0 mm` recess step-out depth and `45°` lower gusset clearance against your monitor's VESA recess and Ergotron / VESA plate.

---

## Verification Summary (`verification_report.json`)

Verified via `verify_enclosure.py check` after the final build:
- **Manifold Errors:** `0` (`is_closed = true`, `is_valid = true` on all 8 printable plates and 8 docked verification solids)
- **Boolean Collisions:** `0` (`0.0000 mm³` across all docked foot and M4 thumbscrew checks)
- **Bed-Adhesion Flatness:** All 8 printable `.stl` models sit flush at `ZMin = 0.0000 mm`
- **Minimum Clearances:** Docked feet `0.0200 mm` (`≥ 0.02 mm`); M4 thumbscrew heads to step-out walls `0.2500 mm` (`≥ 0.24 mm`)
- **Floor Skin Integrity:** `0.0000 mm³` missing in `Z = 1.92..2.40 mm` above all 3 pockets of `Feet_Pocket_Test_Block`

## Regenerate, Verify & Render

```powershell
$SKILL = "$HOME\.gemini\config\skills\freecad-electronics-enclosure\scripts"
uv run "$SKILL\freecad_runner.py" run --script build_test_prints.py
uv run "$SKILL\freecad_runner.py" run --script "$SKILL\verify_enclosure.py" -- check `
  --fcstd Enclosure_Test_Prints.FCStd `
  --pairs-json verify_pairs.json `
  --min-clearance-json verify_clearance.json `
  --post-integrity-json verify_post_integrity.json `
  --output verification_report.json
uv run "$SKILL\freecad_runner.py" run --script render_test_prints.py
```

## Related Enclosure Repositories

These calibration coupons target the **Polo-Home SBC Enclosure** family:
- **[rpi5-p33-wittypi5-enclosure](https://github.com/Plopli/rpi5-p33-wittypi5-enclosure)** — Raspberry Pi 5 + 52Pi P33 + Witty Pi 5 (uses `Pin_Socket_Fit_Test_Coupon.stl`, `Example_Test_Set_Single_Stack.stl`, and snap-in feet).
- **[rpi5-p33-monitor-mount-enclosure](https://github.com/Plopli/rpi5-p33-monitor-mount-enclosure)** — Raspberry Pi 5 + 52Pi P33 + BenQ PD2720U VESA 100×100 dock (uses `Combined_Enclosure_Fit_Test_Coupon.stl`, VESA M4 screw test kit, and snap-in feet).
- **[bpi-r4-enclosure](https://github.com/Plopli/bpi-r4-enclosure)** — Banana Pi BPI-R4 V1.1 router enclosure (uses snap-in feet and `Ø2.10` / `Ø3.00 mm` pin/bore clearances).

## License & Support

Copyright © 2026 **Plopli**

This test-print library (CAD models, STLs, renders, and generation scripts) is licensed under the **[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)](LICENSE)** license:

- **Free for personal use & non-commercial remixes:** You may download, 3D-print, modify, and share derivatives for non-commercial purposes, provided you give appropriate credit to **Plopli** and distribute any derivatives under the same **CC BY-NC-SA 4.0** license.
- **Commercial licensing:** Commercial reproduction, sales of prints/kits/files, or commercial adaptations are **not** permitted under this license. Companies or individuals interested in a paid commercial license (with attribution) are welcome to contact [@Plopli](https://github.com/Plopli) on GitHub.
- **Support the project:** These designs are shared free of charge. If you print them and find them useful, you can support future enclosure designs and test prints via [GitHub Sponsors](https://github.com/sponsors/Plopli) or [Ko-fi](https://ko-fi.com/plopli).

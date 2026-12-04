#!/usr/bin/env python3
"""Render multi-view PNGs for all test prints in Enclosure_Test_Prints.FCStd."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import FreeCAD
import Part

for _scripts_dir in (
    os.environ.get("FREECAD_ENCLOSURE_SCRIPTS"),
    str(Path(__file__).resolve().parent / "scripts"),
):
    if _scripts_dir and Path(_scripts_dir).is_dir() and _scripts_dir not in sys.path:
        sys.path.insert(0, _scripts_dir)

import render_views  # noqa: E402


def main() -> int:
    proj = Path(__file__).resolve().parent
    doc = FreeCAD.openDocument(str(proj / "Enclosure_Test_Prints.FCStd"))
    out_dir = proj / "renders"
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        # 1. Existing Test Prints #1a & #1b (v3 extended 1.00..1.50 mm pin radii)
        ok1 = render_views._render_scene(
            doc,
            [
                ("Pin_Socket_Fit_Test_Coupon", 0.0, 0.0, 0.0, "#16a085", 0.96),
                ("Example_Test_Set_Single_Stack", 56.0, 2.0, 0.0, "#2980b9", 0.96),
            ],
            out_dir / "render_01_pin_socket_and_stack.png",
            "Pin/Socket Fit Coupon v3 (Dia 2.80-3.20 Bores + 2.00-3.00 Pins) & Single-Stack Test Set",
            elev=32,
            azim=-60,
            figsize=(13, 8),
        )

        # 2. Existing Test Print #2 (v3 5-step rabbet + 11-pin strip + 11-step Y- dovetail)
        ok2 = render_views._render_scene(
            doc,
            [("Combined_Enclosure_Fit_Test_Coupon", 0.0, 0.0, 0.0, "#16a085", 0.96)],
            out_dir / "render_02_combined_enclosure_coupon.png",
            "Combined Coupon v3: 5-Step Rabbet + 11-Pin Strip + 11-Step Y- Dovetail (11.20-12.20 mm)",
            elev=34,
            azim=-58,
            figsize=(13, 9),
        )

        # 3. NEW 3-Design Feet Test Kit (pocket block flipped upside-down to show pockets)
        block_flip = doc.getObject("Feet_Pocket_Test_Block").Shape.copy()
        block_flip.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
        block_flip.translate(FreeCAD.Vector(0.0, 22.0, 4.80))
        doc.addObject("Part::Feature", "Render_Feet_Block_Flipped").Shape = block_flip
        doc.recompute()

        ok3 = render_views._render_scene(
            doc,
            [
                ("Render_Feet_Block_Flipped", 0.0, 0.0, 0.0, "#2980b9", 0.95),
                ("Feet_Test_TPU_95A", 11.0, 33.0, 0.0, "#16a085", 0.96),
                ("Feet_Test_Rigid_PLA_PETG_ABS", 11.0, 50.0, 0.0, "#d35400", 0.96),
            ],
            out_dir / "render_03_feet_test_kit.png",
            "Support-Free 3-Design Feet Kit: 3-Bay Block (Flipped) + 95A TPU (Teal) + Rigid (Orange)",
            elev=36,
            azim=-65,
            figsize=(13, 9),
        )

        # 4. Cross-section cutaway at Y = 11.0 across all 3 bays
        cut_box = Part.makeBox(56.0, 14.0, 16.0, FreeCAD.Vector(0.0, 11.0, -4.0))
        for src, dst in [
            ("Feet_Pocket_Test_Block", "Detail_Feet_Block"),
            ("Foot_Rigid_Bay1_Docked", "Detail_Bay1_Rigid"),
            ("Foot_TPU_Bay2_Docked", "Detail_Bay2_TPU"),
            ("Foot_TPU_Bay3_Docked", "Detail_Bay3_TPU"),
        ]:
            shp = doc.getObject(src).Shape.common(cut_box)
            doc.addObject("Part::Feature", dst).Shape = shp
        doc.recompute()

        ok4 = render_views._render_scene(
            doc,
            [
                ("Detail_Feet_Block", 0.0, 0.0, 0.0, "#2980b9", 0.70),
                ("Detail_Bay1_Rigid", 0.0, 0.0, 0.0, "#d35400", 0.98),
                ("Detail_Bay2_TPU", 0.0, 0.0, 0.0, "#16a085", 0.98),
                ("Detail_Bay3_TPU", 0.0, 0.0, 0.0, "#f39c12", 0.98),
            ],
            out_dir / "render_04_feet_seated_cutaway.png",
            "Feet Cutaway (Y = 11.0 mm): Bay 1 Split Snap-Clip | Bay 2 Taper Dovetail | Bay 3 Flat Cup",
            elev=16,
            azim=-80,
            figsize=(13, 7),
        )

        # 5. NEW VESA 100x100 M4 Screw Fitting Test Kit
        ok5 = render_views._render_scene(
            doc,
            [
                ("VESA_100mm_Dual_Ear_Fit_Jig", 0.0, 0.0, 0.0, "#16a085", 0.65),
                ("VESA_Jig_M4_Top_Docked", 0.0, 0.0, 0.0, "#f39c12", 1.0),
                ("VESA_Jig_M4_Bot_Docked", 0.0, 0.0, 0.0, "#f39c12", 1.0),
                ("VESA_M4_Slot_Width_Gauge", 25.0, 32.0, 0.0, "#2980b9", 0.68),
                ("VESA_Gauge_M4_Screw_Docked", 25.0, 32.0, 0.0, "#f39c12", 1.0),
            ],
            out_dir / "render_05_vesa_screw_test_kit.png",
            "NEW VESA 100x100 M4 Screw Test Kit: 100 mm Dual-Ear Jig + 4.30/4.60/5.00 mm Slot Gauge",
            elev=34,
            azim=-54,
            figsize=(13, 9),
        )

        # 6. NEW Flush Dovetail Locking-Pin Calibration Set (print orientations)
        ok6 = render_views._render_scene(
            doc,
            [
                ("Coupon_Dovetail_Socket_Set", 0.0, 28.0, 0.0, "#2980b9", 0.96),
                ("Coupon_Dovetail_Key_Set", 88.0, 18.0, 0.0, "#16a085", 0.96),
                ("Coupon_Tweezer_Pins_11x", 0.0, 0.0, 0.0, "#d35400", 0.96),
            ],
            out_dir / "render_06_flush_dovetail_pin_kit.png",
            "NEW Flush Dovetail Locking-Pin Kit: Socket Set (2.8/3.0/3.2) + Key Set (2.9/3.1/3.3) + 11x Pins",
            elev=36,
            azim=-60,
            figsize=(13, 9),
        )

        # 7. Centerline Cutaway at X = 41.0 mm (Dia 3.00 socket + Dia 3.10 key + Dia 2.50 pin)
        flush_cut_box = Part.makeBox(15.0, 20.0, 26.0, FreeCAD.Vector(41.0, -7.0, -1.0))
        for src, dst in [
            ("Coupon_Dovetail_Socket_Set", "Detail_Flush_Socket"),
            ("Flush_Key_1_Docked", "Detail_Flush_Key"),
            ("Flush_Pin_1_Docked", "Detail_Flush_Pin"),
        ]:
            shp = doc.getObject(src).Shape.common(flush_cut_box)
            doc.addObject("Part::Feature", dst).Shape = shp
        doc.recompute()

        ok7 = render_views._render_scene(
            doc,
            [
                ("Detail_Flush_Socket", 0.0, 0.0, 0.0, "#2980b9", 0.72),
                ("Detail_Flush_Key", 0.0, 0.0, 0.0, "#16a085", 0.90),
                ("Detail_Flush_Pin", 0.0, 0.0, 0.0, "#d35400", 0.98),
            ],
            out_dir / "render_07_flush_dovetail_pin_cutaway.png",
            "Flush Dovetail Pin Cutaway (X = 41.0 mm): Dia 3.00 Socket | Dia 3.10 Key | Dia 2.50 Pin",
            elev=14,
            azim=-160,
            figsize=(12, 8),
        )

        print(f"Renders: r1={ok1}, r2={ok2}, r3={ok3}, r4={ok4}, r5={ok5}, r6={ok6}, r7={ok7}")
        return 0 if all((ok1, ok2, ok3, ok4, ok5, ok6, ok7)) else 1
    finally:
        FreeCAD.closeDocument(doc.Name)


if __name__ == "__main__":
    sys.exit(main())

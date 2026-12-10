#!/usr/bin/env python3
"""Render multi-view PNGs & cross-sections for Coupon_D1_S2_Final_Standard.FCStd."""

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


def _add_cut_copy(doc, src_name: str, dst_name: str, cut_box: Part.Shape) -> None:
    shp = doc.getObject(src_name).Shape.common(cut_box)
    doc.addObject("Part::Feature", dst_name).Shape = shp


def main() -> int:
    proj = Path(__file__).resolve().parent
    doc = FreeCAD.openDocument(str(proj / "Coupon_D1_S2_Final_Standard.FCStd"))
    out_dir = proj / "renders"
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        # 1. Full Confirmation Plate Overview (16 print-oriented instances)
        ok1 = render_views._render_scene(
            doc,
            [
                ("Final_D1_Wing_Base", 18.0, 22.0, 0.0, "#2980b9", 0.96),
                ("Final_D1_Wing_Lid", 18.0, 52.0, 0.0, "#16a085", 0.96),
                ("Final_D1_Key", 42.0, 22.0, 0.0, "#f39c12", 0.96),
                ("Final_D1_CamPin", 56.0, 22.0, 0.0, "#d35400", 0.96),
                ("Final_D1_CamPin", 65.0, 22.0, 0.0, "#d35400", 0.96),
                ("Final_D1_CamPin", 56.0, 35.0, 0.0, "#d35400", 0.96),
                ("Final_D1_CamPin", 65.0, 35.0, 0.0, "#d35400", 0.96),
                ("Final_S2_Base_2Post", 80.0, 22.0, 0.0, "#2980b9", 0.96),
                ("Final_S2_Standoff_15mm", 88.0, 48.0, 0.0, "#16a085", 0.96),
                ("Final_S2_Standoff_15mm", 104.0, 48.0, 0.0, "#16a085", 0.96),
                ("Final_S2_Standoff_15mm", 120.0, 48.0, 0.0, "#16a085", 0.96),
                ("Final_S2_Standoff_15mm", 136.0, 48.0, 0.0, "#16a085", 0.96),
                ("Final_S2_Locking_Plug", 88.0, 64.0, 0.0, "#d35400", 0.96),
                ("Final_S2_Locking_Plug", 104.0, 64.0, 0.0, "#d35400", 0.96),
                ("Final_S2_Locking_Plug", 120.0, 64.0, 0.0, "#d35400", 0.96),
                ("Final_S2_Locking_Plug", 136.0, 64.0, 0.0, "#d35400", 0.96),
            ],
            out_dir / "render_15_d1_s2_final_plate.png",
            "Rev 3 Locked Confirmation Plate (D1 Bayonet Cam Lock + Hardened S2 49mm Collet Stack)",
            elev=34,
            azim=-62,
            figsize=(14, 9),
        )

        # 2. Hardened S2 Collet Section (Y >= 42.0 centerline through -X slot & Dia 1.10 relief hole)
        s2_cut = Part.makeBox(24.0, 12.0, 38.0, FreeCAD.Vector(-2.0, 42.0, -1.0))
        _add_cut_copy(doc, "Final_S2_Base_Verify", "Sec_S2_Base", s2_cut)
        _add_cut_copy(doc, "Final_S2_Mock_PCB1_Verify", "Sec_S2_PCB1", s2_cut)
        _add_cut_copy(doc, "Final_S2_Standoff_Post1_Docked", "Sec_S2_Standoff", s2_cut)
        _add_cut_copy(doc, "Final_S2_Mock_PCB2_Verify", "Sec_S2_PCB2", s2_cut)
        _add_cut_copy(doc, "Final_S2_Plug_Post1_Docked", "Sec_S2_Plug", s2_cut)
        doc.recompute()
        ok2 = render_views._render_scene(
            doc,
            [
                ("Sec_S2_Base", 0.0, 0.0, 0.0, "#2980b9", 0.85),
                ("Sec_S2_PCB1", 0.0, 0.0, 0.0, "#27ae60", 0.65),
                ("Sec_S2_Standoff", 0.0, 0.0, 0.0, "#16a085", 0.85),
                ("Sec_S2_PCB2", 0.0, 0.0, 0.0, "#27ae60", 0.65),
                ("Sec_S2_Plug", 0.0, 0.0, 0.0, "#d35400", 0.98),
            ],
            out_dir / "render_16_hardened_s2_collet_section.png",
            "Hardened S2 Section (Y >= 42.0): 4.80mm Slot, Dia 1.10 Hole, 0.35mm Chamfer, Dia 2.45/2.75 Cavity & Bead",
            elev=12,
            azim=-82,
            figsize=(12, 9),
        )

        # 3. D1 Bayonet Cam Lock Section (X >= 0.0 centerline)
        d1_cut = Part.makeBox(18.0, 30.0, 36.0, FreeCAD.Vector(0.0, -20.0, -1.0))
        _add_cut_copy(doc, "Final_D1_Wing_Base", "Sec_D1_Base", d1_cut)
        _add_cut_copy(doc, "Final_D1_Lid_Asm_Docked", "Sec_D1_Lid", d1_cut)
        _add_cut_copy(doc, "Final_D1_Key_Docked", "Sec_D1_Key", d1_cut)
        doc.recompute()
        ok3 = render_views._render_scene(
            doc,
            [
                ("Sec_D1_Base", 0.0, 0.0, 0.0, "#2980b9", 0.78),
                ("Sec_D1_Lid", 0.0, 0.0, 0.0, "#16a085", 0.78),
                ("Sec_D1_Key", 0.0, 0.0, 0.0, "#f39c12", 0.88),
                ("Final_D1_CamPin_Base_Unlocked_Docked", 0.0, 0.0, 0.0, "#d35400", 1.0),
                ("Final_D1_CamPin_Lid_Locked_Docked", 0.0, 0.0, 0.0, "#c0392b", 1.0),
            ],
            out_dir / "render_17_d1_bayonet_final_section.png",
            "Rev 3 Locked D1 Section (X >= 0): 5.60mm Neck, 11.40<->7.64 Key, 0-deg Base vs 90-deg Locked Lid",
            elev=16,
            azim=-145,
            figsize=(12, 8),
        )

        print(f"Final D1/S2 renders: r15={ok1}, r16={ok2}, r17={ok3}")
        return 0 if all((ok1, ok2, ok3)) else 1
    finally:
        FreeCAD.closeDocument(doc.Name)


if __name__ == "__main__":
    sys.exit(main())

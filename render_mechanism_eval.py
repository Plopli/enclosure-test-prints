#!/usr/bin/env python3
"""Render multi-view PNGs & cross-sections for Mechanism_Eval_Suite.FCStd."""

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


def _add_cut_copy(doc, src_name: str, dst_name: str, cut_box: Part.Shape, dx: float = 0.0, dy: float = 0.0) -> None:
    shp = doc.getObject(src_name).Shape.common(cut_box)
    if dx or dy:
        shp.translate(FreeCAD.Vector(dx, dy, 0.0))
    doc.addObject("Part::Feature", dst_name).Shape = shp


def main() -> int:
    proj = Path(__file__).resolve().parent
    doc = FreeCAD.openDocument(str(proj / "Mechanism_Eval_Suite.FCStd"))
    out_dir = proj / "renders"
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        # 1. Overview of Plate 1 (D1, D2, D3 in print orientations)
        ok1 = render_views._render_scene(
            doc,
            [
                ("D1_Wing_Base", 15.0, 22.0, 0.0, "#2980b9", 0.96),
                ("D1_Wing_Lid", 15.0, 52.0, 0.0, "#16a085", 0.96),
                ("D1_Key", 38.0, 22.0, 0.0, "#f39c12", 0.96),
                ("D1_CamPin_N1", 49.0, 22.0, 0.0, "#d35400", 0.96),
                ("D1_CamPin_N2", 57.0, 22.0, 0.0, "#d35400", 0.96),
                ("D1_CamPin_N3", 65.0, 22.0, 0.0, "#d35400", 0.96),
                ("D2_Wing_Base", 92.0, 22.0, 0.0, "#2980b9", 0.96),
                ("D2_Wing_Lid", 92.0, 52.0, 0.0, "#16a085", 0.96),
                ("D2a_Key_SoftDetent", 118.0, 22.0, 0.0, "#f39c12", 0.96),
                ("D2b_Key_PositiveLock", 136.0, 22.0, 0.0, "#e67e22", 0.96),
                ("D3_Wing_Base", 168.0, 22.0, 0.0, "#2980b9", 0.96),
                ("D3_Wing_Lid", 168.0, 52.0, 0.0, "#16a085", 0.96),
                ("D3_Key", 192.0, 22.0, 0.0, "#f39c12", 0.96),
                ("D3_TaperPin_M1", 206.0, 24.0, 0.0, "#d35400", 0.96),
                ("D3_TaperPin_M2", 206.0, 33.0, 0.0, "#d35400", 0.96),
                ("D3_TaperPin_M3", 206.0, 42.0, 0.0, "#d35400", 0.96),
            ],
            out_dir / "render_08_mech_plate1_dovetails.png",
            "Mechanism Plate 1 (D1 Bayonet Cam | D2a/D2b Face-Down Spring Latch | D3 4.5-deg Taper)",
            elev=35,
            azim=-62,
            figsize=(14, 9),
        )

        # 2. Overview of Plate 2 (M2.5 Gauge + S1, S2, S3 in print orientations)
        ok2 = render_views._render_scene(
            doc,
            [
                ("PCB_M25_Hole_Gauge", 0.0, 50.0, 0.0, "#27ae60", 0.96),
                ("S1_Base_Bar", 0.0, 24.0, 0.0, "#2980b9", 0.96),
                ("S1_Standoff_1", 8.0, 8.0, 0.0, "#16a085", 0.96),
                ("S1_Standoff_2", 22.0, 8.0, 0.0, "#16a085", 0.96),
                ("S1_Standoff_3", 36.0, 8.0, 0.0, "#16a085", 0.96),
                ("S1_Plug", 48.0, 8.0, 0.0, "#d35400", 0.96),
                ("S2_Base_Bar", 64.0, 24.0, 0.0, "#2980b9", 0.96),
                ("S2_Standoff_1", 72.0, 8.0, 0.0, "#16a085", 0.96),
                ("S2_Standoff_2", 86.0, 8.0, 0.0, "#16a085", 0.96),
                ("S2_Standoff_3", 100.0, 8.0, 0.0, "#16a085", 0.96),
                ("S2_Plug", 112.0, 8.0, 0.0, "#d35400", 0.96),
                ("S3_Base_Bar", 128.0, 24.0, 0.0, "#2980b9", 0.96),
                ("S3_Standoff", 136.0, 8.0, 0.0, "#16a085", 0.96),
                ("S3_Plug_1", 148.0, 8.0, 0.0, "#d35400", 0.96),
                ("S3_Plug_2", 158.0, 8.0, 0.0, "#d35400", 0.96),
                ("S3_Plug_3", 168.0, 8.0, 0.0, "#d35400", 0.96),
            ],
            out_dir / "render_09_mech_plate2_standoffs.png",
            "Mechanism Plate 2 (PCB M2.5 Gauge + S1 Trilobular | S2 3-Jaw Collet | S3 Taper Plug)",
            elev=35,
            azim=-62,
            figsize=(14, 9),
        )

        # 3. D1 Bayonet Cam Lock Section (X >= 0.00 centerline)
        d1_cut = Part.makeBox(18.0, 30.0, 36.0, FreeCAD.Vector(0.0, -20.0, -1.0))
        _add_cut_copy(doc, "D1_Wing_Base", "Sec_D1_Base", d1_cut)
        _add_cut_copy(doc, "D1_Lid_Asm_Docked", "Sec_D1_Lid", d1_cut)
        _add_cut_copy(doc, "D1_Key_Docked", "Sec_D1_Key", d1_cut)
        doc.recompute()
        ok3 = render_views._render_scene(
            doc,
            [
                ("Sec_D1_Base", 0.0, 0.0, 0.0, "#2980b9", 0.78),
                ("Sec_D1_Lid", 0.0, 0.0, 0.0, "#16a085", 0.78),
                ("Sec_D1_Key", 0.0, 0.0, 0.0, "#f39c12", 0.85),
                ("D1_CamPin_N2_Unlocked_Docked", 0.0, 0.0, 0.0, "#d35400", 1.0),
                ("D1_CamPin_N3_Locked_Docked", 0.0, 0.0, 0.0, "#c0392b", 1.0),
            ],
            out_dir / "render_10_mech_d1_bayonet_section.png",
            "Rev 2 D1 Section (X >= 0): 2.50x4.30 R=0.50 Keyhole, Dia 5.70 Counterbore, 0-deg & 90-deg CamPins",
            elev=16,
            azim=-145,
            figsize=(12, 8),
        )

        # 4. D2 Compliant Spring Latch Section (X >= 50.00 centerline + D2b release pad section)
        d2_cut = Part.makeBox(18.0, 30.0, 36.0, FreeCAD.Vector(50.0, -20.0, -1.0))
        d2b_cut = Part.makeBox(12.0, 34.0, 10.0, FreeCAD.Vector(0.0, -1.0, -1.0))
        _add_cut_copy(doc, "D2_Base_Asm_Docked", "Sec_D2_Base", d2_cut)
        _add_cut_copy(doc, "D2_Lid_Asm_Docked", "Sec_D2_Lid", d2_cut)
        _add_cut_copy(doc, "D2a_Key_Docked", "Sec_D2a_Key", d2_cut)
        _add_cut_copy(doc, "D2b_Key_PositiveLock", "Sec_D2b_Flat", d2b_cut, dx=75.0, dy=0.0)
        doc.recompute()
        ok4 = render_views._render_scene(
            doc,
            [
                ("Sec_D2_Base", 0.0, 0.0, 0.0, "#2980b9", 0.75),
                ("Sec_D2_Lid", 0.0, 0.0, 0.0, "#16a085", 0.75),
                ("Sec_D2a_Key", 0.0, 0.0, 0.0, "#f39c12", 0.98),
                ("Sec_D2b_Flat", 0.0, 0.0, 0.0, "#d35400", 0.98),
            ],
            out_dir / "render_11_mech_d2_spring_latch_section.png",
            "Rev 2 D2 Section: Flush 1.20 mm Beam + 45-deg Gusset Detent (D2a Docked & D2b Face-Down)",
            elev=20,
            azim=-135,
            figsize=(13, 8),
        )

        # 5. S1 Trilobular 3-Rib Bore + Gentle Taper Section (cut at Y >= 47.8)
        s1_cut = Part.makeBox(52.0, 12.0, 36.0, FreeCAD.Vector(-2.0, 47.8, -1.0))
        _add_cut_copy(doc, "S1_Bar_Verify", "Sec_S1_Bar", s1_cut)
        _add_cut_copy(doc, "S1_Standoff3_Docked", "Sec_S1_Standoff", s1_cut)
        _add_cut_copy(doc, "S1_Plug_Docked", "Sec_S1_Plug", s1_cut)
        doc.recompute()
        ok5 = render_views._render_scene(
            doc,
            [
                ("Sec_S1_Bar", 0.0, 0.0, 0.0, "#2980b9", 0.80),
                ("Sec_S1_Standoff", 0.0, 0.0, 0.0, "#16a085", 0.85),
                ("Sec_S1_Plug", 0.0, 0.0, 0.0, "#d35400", 0.98),
            ],
            out_dir / "render_12_mech_s1_trilobular_section.png",
            "S1 Section (Y >= 47.8): Trilobular 3-Rib Bore (1.0 mm Funnel + 45-deg Bevels) & Taper Pin",
            elev=15,
            azim=-78,
            figsize=(12, 8),
        )

        # 6. S2 Slotted 3-Jaw Compliant Collet + Beaded Pin Section (cut at Y >= 72.8)
        s2_cut = Part.makeBox(52.0, 12.0, 36.0, FreeCAD.Vector(-2.0, 72.8, -1.0))
        _add_cut_copy(doc, "S2_Bar_Verify", "Sec_S2_Bar", s2_cut)
        _add_cut_copy(doc, "S2_Standoff3_Docked", "Sec_S2_Standoff", s2_cut)
        _add_cut_copy(doc, "S2_Plug_Docked", "Sec_S2_Plug", s2_cut)
        doc.recompute()
        ok6 = render_views._render_scene(
            doc,
            [
                ("Sec_S2_Bar", 0.0, 0.0, 0.0, "#2980b9", 0.80),
                ("Sec_S2_Standoff", 0.0, 0.0, 0.0, "#16a085", 0.85),
                ("Sec_S2_Plug", 0.0, 0.0, 0.0, "#d35400", 0.98),
            ],
            out_dir / "render_13_mech_s2_collet_section.png",
            "S2 Section (Y >= 72.8): 3-Jaw Collet Slots, Dia 0.90 Teardrop Relief, Throat & Dia 2.45 Bead",
            elev=15,
            azim=-78,
            figsize=(12, 8),
        )

        # 7. D3 4.5-deg Taper Pin + S3 Stepped Loose / 4.0-deg Taper Section
        d3_cut = Part.makeBox(18.0, 30.0, 36.0, FreeCAD.Vector(100.0, -20.0, -1.0))
        s3_cut = Part.makeBox(36.0, 12.0, 36.0, FreeCAD.Vector(-2.0, 97.8, -1.0))
        _add_cut_copy(doc, "D3_Base_Asm_Docked", "Sec_D3_Base", d3_cut, dx=-100.0, dy=0.0)
        _add_cut_copy(doc, "D3_Lid_Asm_Docked", "Sec_D3_Lid", d3_cut, dx=-100.0, dy=0.0)
        _add_cut_copy(doc, "D3_Key_Docked", "Sec_D3_Key", d3_cut, dx=-100.0, dy=0.0)
        _add_cut_copy(doc, "D3_TaperPin_M1_Docked", "Sec_D3_Pin", d3_cut, dx=-100.0, dy=0.0)
        _add_cut_copy(doc, "S3_Bar_Verify", "Sec_S3_Bar", s3_cut, dx=26.0, dy=-88.0)
        _add_cut_copy(doc, "S3_Standoff_Docked", "Sec_S3_Standoff", s3_cut, dx=26.0, dy=-88.0)
        _add_cut_copy(doc, "S3_Plug2_Docked", "Sec_S3_Plug", s3_cut, dx=26.0, dy=-88.0)
        doc.recompute()
        ok7 = render_views._render_scene(
            doc,
            [
                ("Sec_D3_Base", 0.0, 0.0, 0.0, "#2980b9", 0.78),
                ("Sec_D3_Lid", 0.0, 0.0, 0.0, "#16a085", 0.78),
                ("Sec_D3_Key", 0.0, 0.0, 0.0, "#f39c12", 0.85),
                ("Sec_D3_Pin", 0.0, 0.0, 0.0, "#d35400", 1.0),
                ("Sec_S3_Bar", 0.0, 0.0, 0.0, "#2980b9", 0.80),
                ("Sec_S3_Standoff", 0.0, 0.0, 0.0, "#16a085", 0.85),
                ("Sec_S3_Plug", 0.0, 0.0, 0.0, "#d35400", 1.0),
            ],
            out_dir / "render_14_mech_d3_s3_taper_section.png",
            "D3 (4.5-deg Teardrop Taper Pin) & S3 (Stepped Loose Standoff + 4.0-deg Taper Plug) Sections",
            elev=16,
            azim=-110,
            figsize=(13, 8),
        )

        print(f"Mechanism renders: r8={ok1}, r9={ok2}, r10={ok3}, r11={ok4}, r12={ok5}, r13={ok6}, r14={ok7}")
        return 0 if all((ok1, ok2, ok3, ok4, ok5, ok6, ok7)) else 1
    finally:
        FreeCAD.closeDocument(doc.Name)


if __name__ == "__main__":
    sys.exit(main())

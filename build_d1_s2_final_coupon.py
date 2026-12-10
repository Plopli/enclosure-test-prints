#!/usr/bin/env python3
"""Parametric FreeCAD generator for the Rev 3 Locked Standard Confirmation Coupon (D1 + Hardened S2).

Produces a compact, ~15-minute final validation plate directly calling the canonical
Rev 3 primitives in `enclosure_primitives.py` and B-Rep assertions in `verify_enclosure.py`:
- `Coupon_D1_S2_Final_Standard.FCStd` (saved last with docked verification solids)
- `Coupon_D1_S2_Final_Standard_Assembly.step`
- 7 paired print-oriented exports (`stl/*.stl` @ 0.08 mm & `step/*.step`, all `ZMin == 0.00 mm`):
  1. `Final_D1_Wing_Base`      (26.0 x 18.0 x 15.0 mm upright Base shell + D1 socket)
  2. `Final_D1_Wing_Lid`       (26.0 x 18.0 x 15.0 mm roof-down Lid shell + D1 socket)
  3. `Final_D1_Key`            (11.40 <-> 7.64 x 27.58 mm flat-printed slope-matched D1 key)
  4. `Final_D1_CamPin`         (1.60 mm thick flat-printed bayonet cam pin, 5.60 mm locked neck)
  5. `Final_S2_Base_2Post`     (65.0 x 14.0 x 8.40 mm dual-pedestal bar at exact 49.00 mm RPi pitch)
  6. `Final_S2_Standoff_15mm`  (Dia 6.00 x 15.00 mm Hardened S2 collet + Dia 2.20/2.45 beaded pin)
  7. `Final_S2_Locking_Plug`   (Dia 5.60 x 2.00 mm cap + Dia 2.20/2.45 beaded pin)
"""

from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path

import FreeCAD
import Part

for _scripts_dir in (
    os.environ.get("FREECAD_ENCLOSURE_SCRIPTS"),
    str(Path(__file__).resolve().parent / "scripts"),
):
    if _scripts_dir and Path(_scripts_dir).is_dir() and _scripts_dir not in sys.path:
        sys.path.insert(0, _scripts_dir)

from enclosure_primitives import (  # noqa: E402
    MATERIAL_PROFILES,
    apply_dovetail_bayonet_socket,
    dock_collet_locking_plug,
    dock_dovetail_bayonet_pin,
    dock_dovetail_key_single,
    dock_stacking_standoff,
    export_assembly_step,
    export_printable_part,
    make_collet_female_pedestal,
    make_collet_locking_plug,
    make_collet_stacking_standoff,
    make_dovetail_bayonet_pin,
    make_dovetail_key_bayonet,
    make_dovetail_wing,
    orient_dovetail_key_flat,
)
from verify_enclosure import (  # noqa: E402
    assert_collet_s2_geometry,
    assert_d1_bayonet_kinematics,
    assert_dovetail_key_clearance,
    assert_dovetail_wing_track,
)


@dataclass(frozen=True)
class FinalCouponParams:
    """Single source of truth for the Rev 3 D1 + Hardened S2 confirmation coupon (mm)."""

    material_profile: str = "rev3_universal"
    wall_th: float = 2.40
    floor_th: float = 2.40
    roof_th: float = 2.40

    # D1 split mini-Base + mini-Lid wing pair
    block_w_x: float = 26.00
    grip_depth_y: float = 18.00
    base_h: float = 15.00
    total_h: float = 30.00
    base_lock_z: float = 8.70
    lid_lock_z: float = 22.50
    wing_w: float = 22.00
    wing_dx: float = 5.00
    wing_w_in: float = 8.00
    wing_w_out: float = 12.00
    key_seat_z: float = 2.42  # +0.02 mm above 2.40 mm stop shelf

    # Hardened S2 2-post Base bar (exact Raspberry Pi 49.00 mm hole pitch)
    s2_bar_len_x: float = 65.00
    s2_bar_w_y: float = 14.00
    s2_ped_x1: float = 8.00
    s2_ped_x2: float = 57.00
    s2_ped_y: float = 7.00
    s2_ped_h: float = 6.00    # Base top face Z = 8.40 mm
    s2_standoff_h: float = 15.00
    mock_pcb_th: float = 1.60
    mock_pcb_hole_d: float = 2.75

    label_depth: float = 0.45


P = FinalCouponParams()


def _box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> Part.Shape:
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, FreeCAD.Vector(x0, y0, z0))


def _find_label_font() -> str:
    windir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    for path in (
        os.environ.get("ENCLOSURE_LABEL_FONT", ""),
        str(windir / "arialbd.ttf"),
        str(windir / "arial.ttf"),
        str(windir / "consolab.ttf"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if path and Path(path).is_file():
            return path
    raise FileNotFoundError("No suitable TTF font found; set ENCLOSURE_LABEL_FONT.")


def _make_text(text: str, size: float, depth: float, discretize: bool = False) -> Part.Shape:
    wire_groups = Part.makeWireString(text, _find_label_font(), size, 0.0)
    solids = []
    for wires in wire_groups:
        if not wires:
            continue
        if discretize:
            poly_wires = []
            for w in wires:
                pts = w.discretize(Deflection=0.015)
                if (pts[0] - pts[-1]).Length > 1e-4:
                    pts.append(pts[0])
                poly_wires.append(Part.makePolygon(pts))
            face = Part.makeFace(poly_wires, "Part::FaceMakerBullseye")
        else:
            face = Part.makeFace(wires, "Part::FaceMakerBullseye")
        solids.append(face.extrude(FreeCAD.Vector(0.0, 0.0, depth)))
    if not solids:
        raise ValueError(f"Empty text solid for {text!r}")
    comp = Part.Compound(solids)
    bb = comp.BoundBox
    comp.translate(FreeCAD.Vector(-(bb.XMin + bb.XMax) / 2.0, -(bb.YMin + bb.YMax) / 2.0, -bb.ZMin))
    return comp


def _make_front_wing_label(label: str, z_center: float) -> Part.Shape:
    lbl = _make_text(label, size=3.40, depth=0.45, discretize=True)
    lbl.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 90.0)
    lbl.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 180.0)
    lbl.translate(FreeCAD.Vector(-7.50, 4.90, z_center))
    return lbl


def build_d1_confirmation_parts(p: FinalCouponParams = P) -> dict[str, Part.Shape]:
    """Build Final D1 Base/Lid split wing blocks, key, and flat-printed CamPin using canonical primitives."""
    prof = MATERIAL_PROFILES[p.material_profile]
    mouth_bevel = float(prof["bayonet_wing_mouth_bevel"])
    hx = p.block_w_x / 2.0

    # Mini-Base (Z = 0.00 .. 15.00 mm)
    base_wall = _box(-hx, hx, -p.wall_th, 0.0, 0.0, p.base_h)
    base_floor = _box(-hx, hx, -p.grip_depth_y, -p.wall_th + 0.10, 0.0, p.floor_th)
    base_l = _box(-hx, -hx + p.wall_th, -p.grip_depth_y, -p.wall_th + 0.10, p.floor_th - 0.10, p.base_h)
    base_r = _box(hx - p.wall_th, hx, -p.grip_depth_y, -p.wall_th + 0.10, p.floor_th - 0.10, p.base_h)
    base_wing = make_dovetail_wing(
        0.0, 0.0, side=1, z_wing_min=0.0, z_slot_min=p.floor_th, z_top=p.base_h,
        w_wing_x=p.wing_w, dx_wing=p.wing_dx, w_inner=p.wing_w_in, w_outer=p.wing_w_out,
        mouth_bevel=mouth_bevel,
    )
    base = base_wall.fuse(base_floor).fuse(base_l).fuse(base_r).fuse(base_wing)
    base = apply_dovetail_bayonet_socket(
        base,
        center_u=0.0,
        wall_outer=0.0,
        z_lock=p.base_lock_z,
        side=1,
        axis="y",
        wall_th=p.wall_th,
        corbel_dir="down",
        z_floor_clamp=p.floor_th + 0.20,
        material_profile=p.material_profile,
    )
    lbl_b_floor = _make_text("D1", size=4.60, depth=p.label_depth + 0.25)
    lbl_b_floor.translate(FreeCAD.Vector(0.0, -11.50, p.floor_th - p.label_depth))
    base = base.cut(lbl_b_floor).fuse(_make_front_wing_label("D1", p.base_lock_z))

    # Mini-Lid (assembled Z = 15.00 .. 30.00 mm)
    lid_wall = _box(-hx, hx, -p.wall_th, 0.0, p.base_h, p.total_h)
    lid_roof = _box(-hx, hx, -p.grip_depth_y, -p.wall_th + 0.10, p.total_h - p.roof_th, p.total_h)
    lid_l = _box(-hx, -hx + p.wall_th, -p.grip_depth_y, -p.wall_th + 0.10, p.base_h, p.total_h - p.roof_th + 0.10)
    lid_r = _box(hx - p.wall_th, hx, -p.grip_depth_y, -p.wall_th + 0.10, p.base_h, p.total_h - p.roof_th + 0.10)
    lid_wing = make_dovetail_wing(
        0.0, 0.0, side=1, z_wing_min=p.base_h, z_slot_min=p.base_h - 0.50, z_top=p.total_h,
        w_wing_x=p.wing_w, dx_wing=p.wing_dx, w_inner=p.wing_w_in, w_outer=p.wing_w_out,
        mouth_bevel=mouth_bevel,
    )
    lid_asm = lid_wall.fuse(lid_roof).fuse(lid_l).fuse(lid_r).fuse(lid_wing)
    lid_asm = apply_dovetail_bayonet_socket(
        lid_asm,
        center_u=0.0,
        wall_outer=0.0,
        z_lock=p.lid_lock_z,
        side=1,
        axis="y",
        wall_th=p.wall_th,
        corbel_dir="up",
        z_roof_clamp=(p.total_h - p.roof_th) - 0.20,
        material_profile=p.material_profile,
    )
    lbl_l_roof = _make_text("D1", size=4.60, depth=p.label_depth + 0.25)
    lbl_l_roof.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    lbl_l_roof.translate(FreeCAD.Vector(0.0, -11.50, (p.total_h - p.roof_th) + p.label_depth))
    lid_asm = lid_asm.cut(lbl_l_roof).fuse(_make_front_wing_label("D1", p.lid_lock_z))

    # Print-oriented Lid (inverted roof-down onto Z = 0.00 mm)
    lid_print = lid_asm.copy()
    lid_print.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    bb_l = lid_print.BoundBox
    lid_print.translate(FreeCAD.Vector(0.0, -bb_l.YMin, p.total_h))

    # Slope-matched 11.40 <-> 7.64 mm flush D1 key with 0.35 mm bed chamfers
    key_h = p.total_h - p.key_seat_z  # 27.58 mm
    key_vert = make_dovetail_key_bayonet(
        height=key_h,
        lock_zs=[p.base_lock_z - p.key_seat_z, p.lid_lock_z - p.key_seat_z],
        dx_wing=p.wing_dx,
        material_profile=p.material_profile,
    )
    lbl_key = _make_text("D1", size=3.00, depth=p.label_depth + 0.20)
    lbl_key.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 90.0)
    lbl_key.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 180.0)
    lbl_key.translate(FreeCAD.Vector(0.0, p.wing_dx - p.label_depth, key_h - 2.60))
    key_vert = key_vert.cut(lbl_key)
    key_flat = orient_dovetail_key_flat(key_vert)

    # Flat-printed bayonet cam pin with locked 5.60 mm neck
    cam_pin = make_dovetail_bayonet_pin(material_profile=p.material_profile)

    return {
        "Final_D1_Wing_Base": base,
        "Final_D1_Wing_Lid": lid_print,
        "Final_D1_Wing_Lid_Asm": lid_asm,
        "Final_D1_Key": key_flat,
        "Final_D1_Key_Vert": key_vert,
        "Final_D1_CamPin": cam_pin,
    }


def build_s2_confirmation_parts(p: FinalCouponParams = P) -> dict[str, Part.Shape]:
    """Build Hardened S2 2-post Base bar (49.00 mm RPi pitch), 15 mm standoff, and locking plug."""
    base_bar = _box(0.0, p.s2_bar_len_x, 0.0, p.s2_bar_w_y, 0.0, p.floor_th)
    lbl = _make_text("S2 49mm", size=4.20, depth=p.label_depth + 0.20)
    lbl.translate(FreeCAD.Vector(p.s2_bar_len_x / 2.0, p.s2_bar_w_y / 2.0, p.floor_th - p.label_depth))
    base_bar = base_bar.cut(lbl)

    for cx in (p.s2_ped_x1, p.s2_ped_x2):
        ped, cutter = make_collet_female_pedestal(
            cx, p.s2_ped_y, z_floor=p.floor_th, standoff_h=p.s2_ped_h, material_profile=p.material_profile
        )
        base_bar = base_bar.fuse(ped).cut(cutter)

    standoff = make_collet_stacking_standoff(
        height=p.s2_standoff_h,
        pcb_hole_r=p.mock_pcb_hole_d / 2.0,
        material_profile=p.material_profile,
    )
    plug = make_collet_locking_plug(
        pcb_hole_r=p.mock_pcb_hole_d / 2.0,
        material_profile=p.material_profile,
    )
    return {
        "Final_S2_Base_2Post": base_bar,
        "Final_S2_Standoff_15mm": standoff,
        "Final_S2_Locking_Plug": plug,
    }


def main() -> int:
    out_dir = Path(__file__).resolve().parent
    stl_dir = out_dir / "stl"
    step_dir = out_dir / "step"
    stl_dir.mkdir(parents=True, exist_ok=True)
    step_dir.mkdir(parents=True, exist_ok=True)

    doc = FreeCAD.newDocument("Coupon_D1_S2_Final_Standard")

    d1 = build_d1_confirmation_parts(P)
    s2 = build_s2_confirmation_parts(P)

    # Run automated B-Rep assertions BEFORE writing any STL/STEP exports
    print("=== Running Rev 3 Locked D1 + Hardened S2 B-Rep Assertions ===")
    w_base_res = assert_dovetail_wing_track(
        d1["Final_D1_Wing_Base"], center_u=0.0, wall_outer=0.0, side=1, axis="y",
        dx_wing=P.wing_dx, z_probe=13.0, label="Final_D1_Wing_Base",
    )
    print(f"  [PASS] WingSlot Final_D1_Wing_Base: {w_base_res}")

    w_lid_res = assert_dovetail_wing_track(
        d1["Final_D1_Wing_Lid_Asm"], center_u=0.0, wall_outer=0.0, side=1, axis="y",
        dx_wing=P.wing_dx, z_probe=28.0, label="Final_D1_Wing_Lid_Asm",
    )
    print(f"  [PASS] WingSlot Final_D1_Wing_Lid_Asm: {w_lid_res}")

    d1_key_clear_test = dock_dovetail_key_single(
        d1["Final_D1_Key_Vert"], center=0.0, wall_coord=0.0, side=1, z_slot=P.key_seat_z + 0.25, axis="y"
    )
    kw_res = assert_dovetail_key_clearance(
        d1_key_clear_test,
        {"Final_D1_Wing_Base": d1["Final_D1_Wing_Base"], "Final_D1_Wing_Lid_Asm": d1["Final_D1_Wing_Lid_Asm"]},
        min_clearance=0.16,
        label="Final_D1_Key",
    )
    print(f"  [PASS] KeyWing Final_D1_Key: {kw_res}")

    d1_key_docked = dock_dovetail_key_single(
        d1["Final_D1_Key_Vert"], center=0.0, wall_coord=0.0, side=1, z_slot=P.key_seat_z, axis="y"
    )
    kin_base = assert_d1_bayonet_kinematics(
        d1["Final_D1_CamPin"], d1_key_docked, d1["Final_D1_Wing_Base"], z_lock=P.base_lock_z,
        center_u=0.0, wall_outer=0.0, side=1, axis="y", dx_wing=P.wing_dx,
    )
    print(f"  [PASS] D1 Kinematics (Base z=8.70): {kin_base}")

    kin_lid = assert_d1_bayonet_kinematics(
        d1["Final_D1_CamPin"], d1_key_docked, d1["Final_D1_Wing_Lid_Asm"], z_lock=P.lid_lock_z,
        center_u=0.0, wall_outer=0.0, side=1, axis="y", dx_wing=P.wing_dx,
    )
    print(f"  [PASS] D1 Kinematics (Lid z=22.50): {kin_lid}")

    z_ped_top = P.floor_th + P.s2_ped_h
    for pidx, ped_x in enumerate((P.s2_ped_x1, P.s2_ped_x2), start=1):
        for pcb_th in (1.60, 1.40):
            s2_res = assert_collet_s2_geometry(
                s2["Final_S2_Base_2Post"],
                s2["Final_S2_Standoff_15mm"],
                s2["Final_S2_Locking_Plug"],
                ped_xy=(ped_x, P.s2_ped_y),
                z_ped_top=z_ped_top,
                standoff_h=P.s2_standoff_h,
                pcb_th=pcb_th,
                pcb_hole_d=P.mock_pcb_hole_d,
            )
            print(f"  [PASS] Hardened S2 Post {pidx} (x={ped_x:.1f}, pcb={pcb_th:.2f} mm): {s2_res}")

    printable_parts: list[tuple[str, Part.Shape]] = [
        ("Final_D1_Wing_Base", d1["Final_D1_Wing_Base"]),
        ("Final_D1_Wing_Lid", d1["Final_D1_Wing_Lid"]),
        ("Final_D1_Key", d1["Final_D1_Key"]),
        ("Final_D1_CamPin", d1["Final_D1_CamPin"]),
        ("Final_S2_Base_2Post", s2["Final_S2_Base_2Post"]),
        ("Final_S2_Standoff_15mm", s2["Final_S2_Standoff_15mm"]),
        ("Final_S2_Locking_Plug", s2["Final_S2_Locking_Plug"]),
    ]

    step_objs = []
    for name, shp in printable_parts:
        assert shp.isClosed(), f"{name} is not closed"
        assert shp.isValid(), f"{name} is not valid"
        assert shp.Volume > 0.0, f"{name} has zero volume"
        assert abs(shp.BoundBox.ZMin) <= 1e-4, f"{name} ZMin={shp.BoundBox.ZMin} != 0.0"
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = shp
        step_objs.append(obj)
        export_printable_part(shp, stl_dir, step_dir, name)

    # Add assembled / docked verification objects cleanly separated from printable origin frame
    doc.addObject("Part::Feature", "Final_D1_Lid_Asm_Docked").Shape = d1["Final_D1_Wing_Lid_Asm"]
    doc.addObject("Part::Feature", "Final_D1_Key_Docked").Shape = d1_key_docked
    doc.addObject("Part::Feature", "Final_D1_CamPin_Base_Unlocked_Docked").Shape = dock_dovetail_bayonet_pin(
        d1["Final_D1_CamPin"], center_u=0.0, wall_outer=0.0, z_lock=P.base_lock_z,
        side=1, axis="y", dx_wing=P.wing_dx, rot_deg=0.0,
    )
    doc.addObject("Part::Feature", "Final_D1_CamPin_Base_Locked_Docked").Shape = dock_dovetail_bayonet_pin(
        d1["Final_D1_CamPin"], center_u=0.0, wall_outer=0.0, z_lock=P.base_lock_z,
        side=1, axis="y", dx_wing=P.wing_dx, rot_deg=90.0,
    )
    doc.addObject("Part::Feature", "Final_D1_CamPin_Lid_Locked_Docked").Shape = dock_dovetail_bayonet_pin(
        d1["Final_D1_CamPin"], center_u=0.0, wall_outer=0.0, z_lock=P.lid_lock_z,
        side=1, axis="y", dx_wing=P.wing_dx, rot_deg=90.0,
    )

    # Hardened S2 dual-post 49.00 mm pitch full stack verification (offset +35 mm in Y)
    y_off = 35.0
    s2_bar_verify = s2["Final_S2_Base_2Post"].copy()
    s2_bar_verify.translate(FreeCAD.Vector(0.0, y_off, 0.0))

    def _make_mock_pcb(z0: float) -> Part.Shape:
        plate = _box(0.0, P.s2_bar_len_x, y_off, y_off + P.s2_bar_w_y, z0, z0 + P.mock_pcb_th)
        z_ax = FreeCAD.Vector(0, 0, 1)
        for hx in (P.s2_ped_x1, P.s2_ped_x2):
            plate = plate.cut(
                Part.makeCylinder(
                    P.mock_pcb_hole_d / 2.0,
                    P.mock_pcb_th + 0.40,
                    FreeCAD.Vector(hx, y_off + P.s2_ped_y, z0 - 0.20),
                    z_ax,
                )
            )
        return plate

    z_pcb1_bot = z_ped_top
    z_pcb1_top = z_pcb1_bot + P.mock_pcb_th
    z_pcb2_bot = z_pcb1_top + P.s2_standoff_h
    z_pcb2_top = z_pcb2_bot + P.mock_pcb_th

    doc.addObject("Part::Feature", "Final_S2_Base_Verify").Shape = s2_bar_verify
    doc.addObject("Part::Feature", "Final_S2_Mock_PCB1_Verify").Shape = _make_mock_pcb(z_pcb1_bot)
    doc.addObject("Part::Feature", "Final_S2_Mock_PCB2_Verify").Shape = _make_mock_pcb(z_pcb2_bot)
    doc.addObject("Part::Feature", "Final_S2_Standoff_Post1_Docked").Shape = dock_stacking_standoff(
        s2["Final_S2_Standoff_15mm"], P.s2_ped_x1, y_off + P.s2_ped_y, z_pcb2_bot
    )
    doc.addObject("Part::Feature", "Final_S2_Standoff_Post2_Docked").Shape = dock_stacking_standoff(
        s2["Final_S2_Standoff_15mm"], P.s2_ped_x2, y_off + P.s2_ped_y, z_pcb2_bot
    )
    doc.addObject("Part::Feature", "Final_S2_Plug_Post1_Docked").Shape = dock_collet_locking_plug(
        s2["Final_S2_Locking_Plug"], P.s2_ped_x1, y_off + P.s2_ped_y, z_pcb2_top
    )
    doc.addObject("Part::Feature", "Final_S2_Plug_Post2_Docked").Shape = dock_collet_locking_plug(
        s2["Final_S2_Locking_Plug"], P.s2_ped_x2, y_off + P.s2_ped_y, z_pcb2_top
    )

    doc.recompute()
    fcstd_path = out_dir / "Coupon_D1_S2_Final_Standard.FCStd"
    doc.saveAs(str(fcstd_path))

    asm_step_path = out_dir / "Coupon_D1_S2_Final_Standard_Assembly.step"
    export_assembly_step(step_objs, asm_step_path)

    pairs = [
        ["Final_D1_Wing_Base", "Final_D1_Lid_Asm_Docked"],
        ["Final_D1_Key_Docked", "Final_D1_Wing_Base"],
        ["Final_D1_Key_Docked", "Final_D1_Lid_Asm_Docked"],
        ["Final_D1_CamPin_Base_Unlocked_Docked", "Final_D1_Wing_Base"],
        ["Final_D1_CamPin_Base_Unlocked_Docked", "Final_D1_Key_Docked"],
        ["Final_D1_CamPin_Base_Locked_Docked", "Final_D1_Wing_Base"],
        ["Final_D1_CamPin_Base_Locked_Docked", "Final_D1_Key_Docked"],
        ["Final_D1_CamPin_Lid_Locked_Docked", "Final_D1_Lid_Asm_Docked"],
        ["Final_D1_CamPin_Lid_Locked_Docked", "Final_D1_Key_Docked"],
        ["Final_S2_Standoff_Post1_Docked", "Final_S2_Base_Verify"],
        ["Final_S2_Standoff_Post2_Docked", "Final_S2_Base_Verify"],
        ["Final_S2_Standoff_Post1_Docked", "Final_S2_Mock_PCB1_Verify"],
        ["Final_S2_Standoff_Post2_Docked", "Final_S2_Mock_PCB1_Verify"],
        ["Final_S2_Standoff_Post1_Docked", "Final_S2_Mock_PCB2_Verify"],
        ["Final_S2_Standoff_Post2_Docked", "Final_S2_Mock_PCB2_Verify"],
        ["Final_S2_Plug_Post1_Docked", "Final_S2_Standoff_Post1_Docked"],
        ["Final_S2_Plug_Post2_Docked", "Final_S2_Standoff_Post2_Docked"],
        ["Final_S2_Plug_Post1_Docked", "Final_S2_Mock_PCB2_Verify"],
        ["Final_S2_Plug_Post2_Docked", "Final_S2_Mock_PCB2_Verify"],
    ]
    (out_dir / "verify_final_d1_s2_pairs.json").write_text(
        json.dumps(pairs, indent=2), encoding="utf-8"
    )

    clearances = [
        ["Final_D1_Key_Docked", "Final_D1_Wing_Base", 0.015],
        ["Final_D1_Key_Docked", "Final_D1_Lid_Asm_Docked", 0.16],
        ["Final_D1_CamPin_Base_Unlocked_Docked", "Final_D1_Wing_Base", 0.015],
        ["Final_D1_CamPin_Base_Locked_Docked", "Final_D1_Wing_Base", 0.015],
        ["Final_D1_CamPin_Lid_Locked_Docked", "Final_D1_Lid_Asm_Docked", 0.015],
    ]
    (out_dir / "verify_final_d1_s2_clearance.json").write_text(
        json.dumps(clearances, indent=2), encoding="utf-8"
    )

    print(f"Generated {len(printable_parts)} paired Rev 3 confirmation parts in stl/ & step/")
    print(f"Saved FCStd: {fcstd_path.name}")
    print(f"Saved STEP:  {asm_step_path.name}")
    FreeCAD.closeDocument(doc.Name)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Parametric FreeCAD generator for the standalone Enclosure_Test_Prints library (v2).

Consolidates the 2 existing enclosure fit-test coupons and adds print-calibrated test prints for:
- Extended pin/socket coupon: Dia 2.80/3.00/3.20 mm bores + Dia 2.00/2.10/2.20/2.30/2.40/2.50 mm pins.
- 5-step Option A rabbet coupon: 1.85 / 1.80 / 1.75 / 1.95 / 2.10 mm lips (0.25..0.00 mm clearance).
- Support-free 3-design snap-in feet test kit (Bay 1 Through-Floor Snap-Hole, Bay 2 Tapered
  Dovetail Cup, Bay 3 Flat Cup / Silicone Bumper Seat) for both 95A TPU and rigid PLA/PETG/ABS.
- BenQ / VESA 100x100 M4 adapter screw fitting (4.30/4.60/5.00 mm width gauge + 100 mm dual-ear jig).
"""

from __future__ import annotations

import json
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

from enclosure_primitives import (  # noqa: E402
    DEFAULT_FEMALE_BORE_R,
    DEFAULT_FEMALE_FUNNEL_H,
    DEFAULT_FEMALE_FUNNEL_R,
    DEFAULT_PIN_ENGAGE,
    DEFAULT_PIN_R,
    DEFAULT_STACK_COLLAR_H,
    DEFAULT_STACK_COLLAR_R,
    DEFAULT_STACK_CONE_H,
    DEFAULT_STACK_TIP_R,
    DEFAULT_WALL_TH,
    export_assembly_step,
    export_printable_part,
    make_female_pedestal,
    make_locking_plug,
    make_pin_socket_test_coupon,
    make_stacking_standoff,
)

# ---------------------------------------------------------------------------
# Shared Enclosure & Test-Print Constants (mm)
# ---------------------------------------------------------------------------
WALL_TH = DEFAULT_WALL_TH       # 2.40 mm
FLOOR_TH = DEFAULT_WALL_TH      # 2.40 mm
PI5_PCB_TH = 1.40
P33_PCB_TH = 1.50
PCB_HOLE_R = 1.375              # Dia 2.75 mm M2.5 mounting hole

# Female-Base Stacking Constants
STANDOFF_BASE_H = 6.00
SPACER_15_H = 15.00
PED_R = 3.20
PED_COLLAR_R = 4.00
PED_COLLAR_H = 0.80
SOCK_BORE_R = DEFAULT_FEMALE_BORE_R         # 1.50 mm (Dia 3.00 mm)
SOCK_FUNNEL_R = DEFAULT_FEMALE_FUNNEL_R     # 2.00 mm (Dia 4.00 mm)
SOCK_FUNNEL_H = DEFAULT_FEMALE_FUNNEL_H     # 1.00 mm
SOCK_DEPTH = 6.00
PIN_R = DEFAULT_PIN_R                       # 1.05 mm (Dia 2.10 mm)
PIN_ENGAGE = DEFAULT_PIN_ENGAGE             # 4.20 mm
PLUG_CAP_R = 2.80
PLUG_CAP_H = 2.00

EXTENDED_BORE_RADII = (1.40, 1.50, 1.60)
EXTENDED_PIN_RADII = (1.00, 1.05, 1.10, 1.15, 1.20, 1.25)

# Option A Rabbet & Y- Dovetail Constants
RABBET_LIP_H = 2.50
RABBET_LIP_CHAMFER = 0.80
RABBET_AXIAL_CLR = 0.40
RABBET_SKIRT_TH = 1.90
DT_WING_W = 22.00
DT_DX = 5.00
DT_W_IN = 8.00
DT_W_OUT = 12.00

# Support-Free 3-Design Feet Test Kit Constants
FOOT_BLOCK_L = 56.00
FOOT_BLOCK_W = 22.00
FOOT_BLOCK_H = 4.80
FOOT_POCKET_Y = 11.00
FOOT_POCKET_XS = [11.00, 28.00, 45.00]
FOOT_BAY1_DZ = -2.52            # Through-floor pad (2.50 mm) leaves 0.02 mm below Z=0.00
FOOT_CUP_DZ = -2.02             # Cup bays (2.00 mm lower pad) leave 0.02 mm below Z=0.00

# VESA M4 Adapter Screw Test Constants
VESA_TH = 3.00
VESA_PITCH_Z = 100.00
VESA_SLOT_CANONICAL_W = 4.30    # Print-verified 0.15 mm per flank over M4 (Dia 4.00 mm)
VESA_M4_SHANK_R = 2.00          # Dia 4.00 mm M4 screw shank
VESA_M4_HEAD_R = 5.75           # Dia 11.50 mm thumbscrew head


def make_box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> Part.Shape:
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, FreeCAD.Vector(x0, y0, z0))


# ---------------------------------------------------------------------------
# 1. Existing Test Prints (#1a, #1b, #2 — Updated with v2 Pin & Rabbet Ranges)
# ---------------------------------------------------------------------------
def build_example_test_stack_plate() -> Part.Shape:
    """Exact replica of Example_Test_Set_Single_Stack from RPi5_P33_WittyPi5_Enclosure."""
    ped_block = make_box(0.0, 14.0, 0.0, 14.0, 0.0, FLOOR_TH)
    ped, pocket = make_female_pedestal(
        7.0,
        7.0,
        FLOOR_TH,
        STANDOFF_BASE_H,
        ped_r=PED_R,
        base_collar_r=PED_COLLAR_R,
        base_collar_h=PED_COLLAR_H,
        bore_r=SOCK_BORE_R,
        funnel_r=SOCK_FUNNEL_R,
        funnel_h=SOCK_FUNNEL_H,
        sock_depth=SOCK_DEPTH,
    )
    ped_block = ped_block.fuse(ped).cut(pocket)

    standoff_15 = make_stacking_standoff(
        height=SPACER_15_H,
        lower_pcb_th=P33_PCB_TH,
        pin_engage=PIN_ENGAGE,
        bore_r=SOCK_BORE_R,
        funnel_r=SOCK_FUNNEL_R,
        funnel_h=SOCK_FUNNEL_H,
        sock_depth=SOCK_DEPTH,
        pin_r=PIN_R,
        collar_r=DEFAULT_STACK_COLLAR_R,
        collar_h=DEFAULT_STACK_COLLAR_H,
        tip_r=DEFAULT_STACK_TIP_R,
        cone_h=DEFAULT_STACK_CONE_H,
        pcb_hole_r=PCB_HOLE_R,
    )
    standoff_15.translate(FreeCAD.Vector(22.0, 7.0, 0.0))

    plug_single = make_locking_plug(
        pcb_th=P33_PCB_TH,
        shaft_below_pcb=PIN_ENGAGE,
        shaft_r=PIN_R,
        tip_r=DEFAULT_STACK_TIP_R,
        cone_h=DEFAULT_STACK_CONE_H,
        cap_r=PLUG_CAP_R,
        cap_h=PLUG_CAP_H,
        collar_r=DEFAULT_STACK_COLLAR_R,
        collar_h=DEFAULT_STACK_COLLAR_H,
    )
    plug_single.translate(FreeCAD.Vector(34.0, 7.0, 0.0))

    return ped_block.fuse(standoff_15).fuse(plug_single)


def _make_dovetail_male_prism(
    height: float,
    w_inner: float = DT_W_IN,
    w_outer: float = DT_W_OUT,
    dx_wing: float = DT_DX,
    tol_k: float = 0.40,
    tol_y: float = 0.30,
    top_chamfer: float = 0.80,
) -> Part.Shape:
    """Build a vertical male dovetail rail section centered at X=0 in local Y=[0..dx_wing-tol_y]."""
    half_in = (w_inner - 2.0 * tol_k) / 2.0
    half_out = (w_outer - 2.0 * tol_k) / 2.0
    y_outer_face = dx_wing - tol_y
    y_neck_face = tol_y

    pts = [
        FreeCAD.Vector(-half_in, -0.40, 0.0),
        FreeCAD.Vector(-half_in, y_neck_face, 0.0),
        FreeCAD.Vector(-half_out, y_outer_face, 0.0),
        FreeCAD.Vector(half_out, y_outer_face, 0.0),
        FreeCAD.Vector(half_in, y_neck_face, 0.0),
        FreeCAD.Vector(half_in, -0.40, 0.0),
    ]
    pts.append(pts[0])
    rail = Part.Face(Part.makePolygon(pts)).extrude(FreeCAD.Vector(0.0, 0.0, height))

    if top_chamfer > 0:
        top_edges = [
            e for e in rail.Edges
            if abs(e.BoundBox.ZMin - height) < 0.01 and abs(e.BoundBox.ZMax - height) < 0.01
            and e.BoundBox.YMax > 0.0
        ]
        if top_edges:
            rail = rail.makeChamfer(top_chamfer, top_edges)
    return rail


def build_combined_fit_test_coupon() -> Part.Shape:
    """Combined Fit_Test_Coupon v2:
    - 5-step Option A rabbet bar (1.85 / 1.80 / 1.75 / 1.95 / 2.10 mm lips, 1..5 notches) + Lid gauge
    - Extended Pin/Socket strip (Dia 2.80/3.00/3.20 bores + Dia 2.00..2.50 mm pins, 1..6 notches)
    - 15 mm tall Y- dovetail wing + male rail dock stub.
    """
    seg_w = 14.00
    lip_ths = (1.85, 1.80, 1.75, 1.95, 2.10)  # 0.25, 0.30, 0.35, 0.15, 0.00 mm nominal clr
    base_floor_h = 2.40
    bar_corbel_h = 1.60
    bar_z_part = base_floor_h + bar_corbel_h
    bar_lip_h = RABBET_LIP_H

    bar_parts = [make_box(0.0, len(lip_ths) * seg_w, -4.40, 0.40, 0.0, base_floor_h - 0.05)]
    for idx, lip_th in enumerate(lip_ths):
        x0 = idx * seg_w + (0.20 if idx > 0 else 0.0)
        x1 = (idx + 1) * seg_w - (0.20 if idx < len(lip_ths) - 1 else 0.0)
        pts = [
            FreeCAD.Vector(0.0, -4.50, 0.0),
            FreeCAD.Vector(0.0, 0.50, 0.0),
            FreeCAD.Vector(0.0, 0.50, base_floor_h),
            FreeCAD.Vector(0.0, -2.10, base_floor_h),
            FreeCAD.Vector(0.0, -0.50, bar_z_part),
            FreeCAD.Vector(0.0, -0.50, bar_z_part + bar_lip_h),
            FreeCAD.Vector(0.0, -0.50 - lip_th + RABBET_LIP_CHAMFER, bar_z_part + bar_lip_h),
            FreeCAD.Vector(0.0, -0.50 - lip_th, bar_z_part + bar_lip_h - RABBET_LIP_CHAMFER),
            FreeCAD.Vector(0.0, -0.50 - lip_th, bar_z_part),
            FreeCAD.Vector(0.0, -4.50, bar_z_part),
        ]
        pts.append(pts[0])
        seg = Part.Face(Part.makePolygon(pts)).extrude(FreeCAD.Vector(x1 - x0, 0.0, 0.0))
        seg.translate(FreeCAD.Vector(x0, 0.0, 0.0))
        bar_parts.append(seg)

    rabbet_bar = bar_parts[0]
    for p in bar_parts[1:]:
        rabbet_bar = rabbet_bar.fuse(p)
    for idx in range(len(lip_ths)):
        cx = (idx + 0.5) * seg_w
        for n in range(idx + 1):
            nx = cx + (n - idx * 0.5) * 1.8 - 0.45
            rabbet_bar = rabbet_bar.cut(make_box(nx, nx + 0.90, -4.8, -3.7, -0.1, 1.5))
    rabbet_bar.translate(FreeCAD.Vector(0.0, 35.00, 0.0))

    gauge_w = 12.00
    gauge_roof = 2.40
    gauge_cavity_h = 3.60
    gauge_skirt_h = RABBET_LIP_H + RABBET_AXIAL_CLR
    g_pts = [
        FreeCAD.Vector(0.0, 0.0, 0.0),
        FreeCAD.Vector(0.0, 10.0, 0.0),
        FreeCAD.Vector(0.0, 10.0, gauge_roof),
        FreeCAD.Vector(0.0, WALL_TH, gauge_roof),
        FreeCAD.Vector(0.0, WALL_TH, gauge_roof + gauge_cavity_h),
        FreeCAD.Vector(0.0, RABBET_SKIRT_TH, gauge_roof + gauge_cavity_h),
        FreeCAD.Vector(0.0, RABBET_SKIRT_TH, gauge_roof + gauge_cavity_h + gauge_skirt_h),
        FreeCAD.Vector(0.0, 0.0, gauge_roof + gauge_cavity_h + gauge_skirt_h),
    ]
    g_pts.append(g_pts[0])
    gauge = Part.Face(Part.makePolygon(g_pts)).extrude(FreeCAD.Vector(gauge_w, 0.0, 0.0))
    gauge.translate(FreeCAD.Vector(74.00, 28.00, 0.0))

    pin_sock = make_pin_socket_test_coupon(
        bore_radii=EXTENDED_BORE_RADII,
        pin_radii=EXTENDED_PIN_RADII,
        sock_depth=SOCK_DEPTH,
        pin_total_h=PI5_PCB_TH + PIN_ENGAGE,
    )
    pin_sock.translate(FreeCAD.Vector(0.0, 10.00, 0.0))

    wing_block = make_box(0.0, DT_WING_W, -DT_DX, 3.00, 0.0, 15.00)
    wing_slot_pts = [
        FreeCAD.Vector(DT_WING_W / 2.0 - 6.20, 0.50, 2.40),
        FreeCAD.Vector(DT_WING_W / 2.0 - 3.80, -DT_DX - 0.50, 2.40),
        FreeCAD.Vector(DT_WING_W / 2.0 + 3.80, -DT_DX - 0.50, 2.40),
        FreeCAD.Vector(DT_WING_W / 2.0 + 6.20, 0.50, 2.40),
    ]
    wing_slot_pts.append(wing_slot_pts[0])
    wing_slot = Part.Face(Part.makePolygon(wing_slot_pts)).extrude(FreeCAD.Vector(0.0, 0.0, 13.50))
    wing_assembly = wing_block.cut(wing_slot)
    wing_assembly.translate(FreeCAD.Vector(54.00, 16.00, 0.0))

    rail_stub_back = make_box(-8.00, 8.00, -3.30, -0.30, 0.0, 15.00)
    rail_stub_male = _make_dovetail_male_prism(height=15.00, top_chamfer=0.80)
    rail_stub = rail_stub_back.fuse(rail_stub_male)
    rail_stub.translate(FreeCAD.Vector(65.00, 3.30, 0.0))

    return rabbet_bar.fuse(gauge).fuse(pin_sock).fuse(wing_assembly).fuse(rail_stub)


# ---------------------------------------------------------------------------
# 2. NEW Support-Free 3-Design Feet Test Kit (Zero Floating Mid-Air Loops)
# ---------------------------------------------------------------------------
def build_feet_pocket_test_block() -> Part.Shape:
    """Build 3-design 2.40 mm Base floor coupon with zero mid-air stepped circular overhangs."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    block = make_box(0.0, FOOT_BLOCK_L, 0.0, FOOT_BLOCK_W, 0.0, FOOT_BLOCK_H)
    top_recess = make_box(3.0, FOOT_BLOCK_L - 3.0, 3.0, FOOT_BLOCK_W - 3.0, FLOOR_TH, FOOT_BLOCK_H + 0.5)
    block = block.cut(top_recess)

    # Bay 1 (X = 11.0, 1 notch): Clean vertical Dia 5.20 mm through-floor snap-hole + chamfers
    cx1 = FOOT_POCKET_XS[0]
    b1_bore = Part.makeCylinder(2.60, 2.60, FreeCAD.Vector(cx1, FOOT_POCKET_Y, -0.10), z_axis)
    b1_bot_ch = Part.makeCone(3.00, 2.60, 0.40, FreeCAD.Vector(cx1, FOOT_POCKET_Y, 0.00), z_axis)
    b1_bot_under = Part.makeCylinder(3.00, 0.10, FreeCAD.Vector(cx1, FOOT_POCKET_Y, -0.10), z_axis)
    b1_top_ch = Part.makeCone(2.60, 2.90, 0.30, FreeCAD.Vector(cx1, FOOT_POCKET_Y, 2.10), z_axis)
    b1_top_over = Part.makeCylinder(2.90, 0.10, FreeCAD.Vector(cx1, FOOT_POCKET_Y, 2.40), z_axis)
    bay1_cutter = b1_bore.fuse(b1_bot_ch).fuse(b1_bot_under).fuse(b1_top_ch).fuse(b1_top_over)
    block = block.cut(bay1_cutter)

    # Bay 2 (X = 28.0, 2 notches): Single-depth tapered dovetail cup (R 4.80 -> 5.40, Z 0..1.50)
    cx2 = FOOT_POCKET_XS[1]
    b2_cone = Part.makeCone(4.80, 5.40, 1.50, FreeCAD.Vector(cx2, FOOT_POCKET_Y, 0.00), z_axis)
    b2_under = Part.makeCylinder(4.80, 0.10, FreeCAD.Vector(cx2, FOOT_POCKET_Y, -0.10), z_axis)
    block = block.cut(b2_cone.fuse(b2_under))

    # Bay 3 (X = 45.0, 3 notches): Single-depth flat cup (Dia 10.40 x 1.40 mm) + 0.40 mm entry chamfer
    cx3 = FOOT_POCKET_XS[2]
    b3_cup = Part.makeCylinder(5.20, 1.50, FreeCAD.Vector(cx3, FOOT_POCKET_Y, -0.10), z_axis)
    b3_ch = Part.makeCone(5.60, 5.20, 0.40, FreeCAD.Vector(cx3, FOOT_POCKET_Y, 0.00), z_axis)
    b3_under = Part.makeCylinder(5.60, 0.10, FreeCAD.Vector(cx3, FOOT_POCKET_Y, -0.10), z_axis)
    block = block.cut(b3_cup.fuse(b3_ch).fuse(b3_under))

    # 1, 2, 3 identification notches along front top rim (strictly above Z = 2.40)
    for idx, cx in enumerate(FOOT_POCKET_XS):
        for n in range(idx + 1):
            nx = cx + (n - idx * 0.5) * 2.2 - 0.5
            block = block.cut(make_box(nx, nx + 1.0, -0.2, 1.4, 2.8, FOOT_BLOCK_H + 0.2))

    return block


def _cut_foot_rim_notches(foot: Part.Shape, pad_r: float, notch_count: int) -> Part.Shape:
    """Cut 1..N crisp radial identification ticks on the -Y bottom outer rim (Z = 0..1.00 mm)."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    for n in range(notch_count):
        ang_deg = (n - (notch_count - 1) * 0.5) * 16.0
        tick = make_box(-0.40, 0.40, -pad_r - 0.50, -pad_r + 0.80, -0.10, 1.00)
        tick.rotate(FreeCAD.Vector(0.0, 0.0, 0.0), z_axis, ang_deg)
        foot = foot.cut(tick)
    return foot


def _make_through_snap_foot(
    neck_r: float,
    barb_r: float,
    barb_top_z: float,
    notch_count: int,
    split_kerf: float = 0.0,
) -> Part.Shape:
    """Build Bay-1 through-floor barbed snap foot (solid TPU stud or split-prong rigid clip)."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    pad = Part.makeCylinder(5.00, 2.50, FreeCAD.Vector(0.0, 0.0, 0.0), z_axis)
    neck = Part.makeCylinder(neck_r, 2.55, FreeCAD.Vector(0.0, 0.0, 2.40), z_axis)
    barb_cone = Part.makeCone(neck_r, barb_r, barb_top_z - 4.95, FreeCAD.Vector(0.0, 0.0, 4.95), z_axis)
    tip_cone = Part.makeCone(barb_r, 1.60, 6.45 - barb_top_z, FreeCAD.Vector(0.0, 0.0, barb_top_z), z_axis)
    foot = pad.fuse(neck).fuse(barb_cone).fuse(tip_cone)

    if split_kerf > 0:
        half_k = split_kerf / 2.0
        kerf_cut = make_box(-half_k, half_k, -3.20, 3.20, 1.50, 6.60)
        foot = foot.cut(kerf_cut)

    return _cut_foot_rim_notches(foot, 5.00, notch_count)


def _make_taper_dovetail_foot(
    taper_r0: float,
    taper_r1: float,
    tip_r: float,
    notch_count: int,
    cross_kerf: float = 0.0,
) -> Part.Shape:
    """Build Bay-2 tapered dovetail snap plug (solid TPU or 4-petal split-collar rigid)."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    pad = Part.makeCylinder(5.00, 2.00, FreeCAD.Vector(0.0, 0.0, 0.0), z_axis)
    collar = Part.makeCylinder(taper_r0, 0.10, FreeCAD.Vector(0.0, 0.0, 1.90), z_axis)
    taper = Part.makeCone(taper_r0, taper_r1, 1.00, FreeCAD.Vector(0.0, 0.0, 2.00), z_axis)
    lead_in = Part.makeCone(taper_r1, tip_r, 0.40, FreeCAD.Vector(0.0, 0.0, 3.00), z_axis)
    foot = pad.fuse(collar).fuse(taper).fuse(lead_in)

    if cross_kerf > 0:
        half_k = cross_kerf / 2.0
        kerf_x = make_box(-half_k, half_k, -5.20, 5.20, 1.40, 3.60)
        kerf_y = make_box(-5.20, 5.20, -half_k, half_k, 1.40, 3.60)
        foot = foot.cut(kerf_x).cut(kerf_y)

    return _cut_foot_rim_notches(foot, 5.00, notch_count)


def _make_flat_cup_foot(
    cyl_r: float,
    cyl_h: float,
    chamfer: float,
    notch_count: int,
) -> Part.Shape:
    """Build Bay-3 straight friction/glue plug for simple flat cup pocket."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    body = Part.makeCylinder(cyl_r, cyl_h, FreeCAD.Vector(0.0, 0.0, 0.0), z_axis)
    top_ch = Part.makeCone(cyl_r, cyl_r - chamfer, chamfer, FreeCAD.Vector(0.0, 0.0, cyl_h), z_axis)
    foot = body.fuse(top_ch)
    return _cut_foot_rim_notches(foot, cyl_r, notch_count)


def build_tpu_feet_test_plate() -> tuple[Part.Shape, dict[str, Part.Shape]]:
    """Build 3 marked 95A TPU feet matching Bay 1, Bay 2, and Bay 3."""
    singles = {
        "Foot_TPU_Bay1": _make_through_snap_foot(neck_r=2.40, barb_r=2.85, barb_top_z=5.45, notch_count=1),
        "Foot_TPU_Bay2": _make_taper_dovetail_foot(taper_r0=4.60, taper_r1=5.10, tip_r=4.50, notch_count=2),
        "Foot_TPU_Bay3": _make_flat_cup_foot(cyl_r=5.05, cyl_h=2.90, chamfer=0.40, notch_count=3),
    }
    offsets = [("Foot_TPU_Bay1", 0.0), ("Foot_TPU_Bay2", 15.0), ("Foot_TPU_Bay3", 30.0)]
    plate_parts = []
    for name, dx in offsets:
        fc = singles[name].copy()
        fc.translate(FreeCAD.Vector(dx, 0.0, 0.0))
        plate_parts.append(fc)

    plate = plate_parts[0]
    for p in plate_parts[1:]:
        plate = plate.fuse(p)
    return plate, singles


def build_rigid_feet_test_plate() -> tuple[Part.Shape, dict[str, Part.Shape]]:
    """Build 3 marked rigid PLA/PETG/ABS/ASA feet matching Bay 1, Bay 2, and Bay 3."""
    singles = {
        "Foot_Rigid_Bay1": _make_through_snap_foot(
            neck_r=2.35, barb_r=2.75, barb_top_z=5.40, notch_count=1, split_kerf=1.10
        ),
        "Foot_Rigid_Bay2": _make_taper_dovetail_foot(
            taper_r0=4.55, taper_r1=4.95, tip_r=4.35, notch_count=2, cross_kerf=0.80
        ),
        "Foot_Rigid_Bay3": _make_flat_cup_foot(cyl_r=4.925, cyl_h=2.80, chamfer=0.50, notch_count=3),
    }
    offsets = [("Foot_Rigid_Bay1", 0.0), ("Foot_Rigid_Bay2", 15.0), ("Foot_Rigid_Bay3", 30.0)]
    plate_parts = []
    for name, dx in offsets:
        fc = singles[name].copy()
        fc.translate(FreeCAD.Vector(dx, 0.0, 0.0))
        plate_parts.append(fc)

    plate = plate_parts[0]
    for p in plate_parts[1:]:
        plate = plate.fuse(p)
    return plate, singles


# ---------------------------------------------------------------------------
# 3. VESA 100x100 M4 Adapter Screw Fitting Test Kit
# ---------------------------------------------------------------------------
def build_vesa_m4_slot_width_gauge() -> Part.Shape:
    """Build 3-bay M4 U-slot width gauge (4.30 / 4.60 / 5.00 mm) with 15 mm step-out walls."""
    y_axis = FreeCAD.Vector(0, 1, 0)
    gauge = make_box(0.0, 54.0, 0.0, VESA_TH, 0.0, 14.0)

    wall_xs = [15.0, 33.0, 51.0]
    for idx, xw in enumerate(wall_xs):
        wall = make_box(xw, xw + VESA_TH, 0.0, 15.0, 0.0, 14.0)
        gauge = gauge.fuse(wall)
        for k in range(idx + 1):
            yc = 8.0 + (k - idx * 0.5) * 2.5 - 0.6
            notch = make_box(xw - 0.5, xw + VESA_TH + 0.5, yc, yc + 1.2, 12.0, 14.5)
            gauge = gauge.cut(notch)

    slot_specs = [(9.0, 4.30), (27.0, 4.60), (45.0, 5.00)]
    for cx, slot_w in slot_specs:
        r = slot_w / 2.0
        rect = make_box(cx - r, cx + r, -0.5, VESA_TH + 0.5, 8.00, 14.5)
        arc = Part.makeCylinder(r, VESA_TH + 1.0, FreeCAD.Vector(cx, -0.5, 8.00), y_axis)
        gauge = gauge.cut(rect).cut(arc)

    return gauge


def build_vesa_100mm_dual_ear_fit_jig() -> Part.Shape:
    """Build exact 1:1 100.00 mm pitch BenQ PD2720U dual-ear spine + 15 mm step-out in print pose."""
    x_plate_out = -23.50
    x_plate_in = x_plate_out + VESA_TH
    x_step_in = x_plate_out + 15.00

    y_ear_min = -37.00
    y_ear_max = -19.00
    y_screw = -28.00
    y_step_wall_min = y_ear_max - VESA_TH

    z_top = 44.30
    z_top_screw = 36.30
    z_top_ear_bot = z_top_screw - 6.00
    z_bot_screw = z_top_screw - VESA_PITCH_Z
    z_bot_ear_bot = z_bot_screw - 6.00
    z_bot_ear_top = z_bot_screw + 8.00

    ear_top = make_box(x_plate_out, x_plate_in, y_ear_min, y_ear_max, z_top_ear_bot, z_top)
    ear_bot = make_box(x_plate_out, x_plate_in, y_ear_min, y_ear_max, z_bot_ear_bot, z_bot_ear_top)

    def _cut_vesa_u_slot(ear: Part.Shape, z_screw: float, z_ear_b: float) -> Part.Shape:
        slot_rect = make_box(
            x_plate_out - 0.5,
            x_plate_in + 0.5,
            y_screw - VESA_SLOT_CANONICAL_W / 2.0,
            y_screw + VESA_SLOT_CANONICAL_W / 2.0,
            z_ear_b - 0.5,
            z_screw,
        )
        slot_arc = Part.makeCylinder(
            VESA_SLOT_CANONICAL_W / 2.0,
            VESA_TH + 1.0,
            FreeCAD.Vector(x_plate_out - 0.5, y_screw, z_screw),
            FreeCAD.Vector(1, 0, 0),
        )
        return ear.cut(slot_rect).cut(slot_arc)

    ear_top = _cut_vesa_u_slot(ear_top, z_top_screw, z_top_ear_bot)
    ear_bot = _cut_vesa_u_slot(ear_bot, z_bot_screw, z_bot_ear_bot)

    vert_spine = make_box(x_plate_out, x_step_in, y_step_wall_min, y_ear_max, z_bot_ear_bot, z_top)
    gusset_yz = [
        FreeCAD.Vector(0.0, y_ear_min, z_bot_ear_top),
        FreeCAD.Vector(0.0, y_step_wall_min + 0.5, z_bot_ear_top),
        FreeCAD.Vector(0.0, y_step_wall_min + 0.5, z_bot_ear_top + 16.0),
    ]
    gusset_yz.append(gusset_yz[0])
    gusset = Part.Face(Part.makePolygon(gusset_yz)).extrude(FreeCAD.Vector(VESA_TH, 0.0, 0.0))
    gusset.translate(FreeCAD.Vector(x_plate_out, 0.0, 0.0))

    jig = ear_top.fuse(ear_bot).fuse(vert_spine).fuse(gusset)
    jig.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 1, 0), -90.0)
    jig.translate(FreeCAD.Vector(z_top, -y_ear_min, -x_plate_out))
    return jig


def make_m4_thumbscrew_mockup(axis: str = "y") -> Part.Shape:
    """Build M4 shank (Dia 4.00 mm) + thumbscrew head (Dia 11.50 mm) mockup."""
    if axis == "y":
        y_axis = FreeCAD.Vector(0, 1, 0)
        shank = Part.makeCylinder(VESA_M4_SHANK_R, 10.0, FreeCAD.Vector(0.0, -4.0, 0.0), y_axis)
        head = Part.makeCylinder(VESA_M4_HEAD_R, 7.0, FreeCAD.Vector(0.0, 3.30, 0.0), y_axis)
        return shank.fuse(head)
    if axis == "z":
        z_axis = FreeCAD.Vector(0, 0, 1)
        shank = Part.makeCylinder(VESA_M4_SHANK_R, 10.0, FreeCAD.Vector(0.0, 0.0, -4.0), z_axis)
        head = Part.makeCylinder(VESA_M4_HEAD_R, 7.0, FreeCAD.Vector(0.0, 0.0, 3.30), z_axis)
        return shank.fuse(head)
    raise ValueError(f"Unsupported axis: {axis}")


def main() -> int:
    out_dir = Path(__file__).resolve().parent
    out_dir.mkdir(parents=True, exist_ok=True)
    stl_dir = out_dir / "stl"
    step_dir = out_dir / "step"
    stl_dir.mkdir(parents=True, exist_ok=True)
    step_dir.mkdir(parents=True, exist_ok=True)

    doc = FreeCAD.newDocument("Enclosure_Test_Prints")

    # 1. Existing Test Prints (v2 extended pin & rabbet ranges)
    pin_socket_coupon = make_pin_socket_test_coupon(
        bore_radii=EXTENDED_BORE_RADII,
        pin_radii=EXTENDED_PIN_RADII,
        sock_depth=SOCK_DEPTH,
        pin_total_h=PI5_PCB_TH + PIN_ENGAGE,
    )
    example_stack = build_example_test_stack_plate()
    combined_coupon = build_combined_fit_test_coupon()

    # 2. NEW Support-Free 3-Design Feet Test Kit
    feet_block = build_feet_pocket_test_block()
    tpu_feet_plate, tpu_singles = build_tpu_feet_test_plate()
    rigid_feet_plate, rigid_singles = build_rigid_feet_test_plate()

    # 3. VESA 100x100 M4 Screw Fitting Test Kit
    vesa_gauge = build_vesa_m4_slot_width_gauge()
    vesa_dual_jig = build_vesa_100mm_dual_ear_fit_jig()

    printable_parts = [
        ("Pin_Socket_Fit_Test_Coupon", pin_socket_coupon),
        ("Example_Test_Set_Single_Stack", example_stack),
        ("Combined_Enclosure_Fit_Test_Coupon", combined_coupon),
        ("Feet_Pocket_Test_Block", feet_block),
        ("Feet_Test_TPU_95A", tpu_feet_plate),
        ("Feet_Test_Rigid_PLA_PETG_ABS", rigid_feet_plate),
        ("VESA_M4_Slot_Width_Gauge", vesa_gauge),
        ("VESA_100mm_Dual_Ear_Fit_Jig", vesa_dual_jig),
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

    # 4. Docked Verification Objects (stored in .FCStd only, not exported as STLs)
    def _dock_foot(foot_shp: Part.Shape, pocket_x: float, dz: float) -> Part.Shape:
        f = foot_shp.copy()
        f.translate(FreeCAD.Vector(pocket_x, FOOT_POCKET_Y, dz))
        return f

    docked_feet = [
        ("Foot_TPU_Bay1_Docked", _dock_foot(tpu_singles["Foot_TPU_Bay1"], FOOT_POCKET_XS[0], FOOT_BAY1_DZ)),
        ("Foot_Rigid_Bay1_Docked", _dock_foot(rigid_singles["Foot_Rigid_Bay1"], FOOT_POCKET_XS[0], FOOT_BAY1_DZ)),
        ("Foot_TPU_Bay2_Docked", _dock_foot(tpu_singles["Foot_TPU_Bay2"], FOOT_POCKET_XS[1], FOOT_CUP_DZ)),
        ("Foot_Rigid_Bay2_Docked", _dock_foot(rigid_singles["Foot_Rigid_Bay2"], FOOT_POCKET_XS[1], FOOT_CUP_DZ)),
        ("Foot_TPU_Bay3_Docked", _dock_foot(tpu_singles["Foot_TPU_Bay3"], FOOT_POCKET_XS[2], FOOT_CUP_DZ)),
        ("Foot_Rigid_Bay3_Docked", _dock_foot(rigid_singles["Foot_Rigid_Bay3"], FOOT_POCKET_XS[2], FOOT_CUP_DZ)),
    ]
    for name, shp in docked_feet:
        doc.addObject("Part::Feature", name).Shape = shp

    m4_gauge_screw = make_m4_thumbscrew_mockup(axis="y")
    m4_gauge_screw.translate(FreeCAD.Vector(9.0, 0.0, 8.00))
    doc.addObject("Part::Feature", "VESA_Gauge_M4_Screw_Docked").Shape = m4_gauge_screw

    m4_jig_top = make_m4_thumbscrew_mockup(axis="z")
    m4_jig_top.translate(FreeCAD.Vector(8.00, 9.00, 0.0))
    doc.addObject("Part::Feature", "VESA_Jig_M4_Top_Docked").Shape = m4_jig_top

    m4_jig_bot = make_m4_thumbscrew_mockup(axis="z")
    m4_jig_bot.translate(FreeCAD.Vector(108.00, 9.00, 0.0))
    doc.addObject("Part::Feature", "VESA_Jig_M4_Bot_Docked").Shape = m4_jig_bot

    doc.recompute()

    fcstd_path = out_dir / "Enclosure_Test_Prints.FCStd"
    doc.saveAs(str(fcstd_path))

    step_path = out_dir / "Enclosure_Test_Prints_Assembly.step"
    export_assembly_step(step_objs, step_path)

    pairs = [[name, "Feet_Pocket_Test_Block"] for name, _ in docked_feet]
    pairs.extend([
        ["VESA_Gauge_M4_Screw_Docked", "VESA_M4_Slot_Width_Gauge"],
        ["VESA_Jig_M4_Top_Docked", "VESA_100mm_Dual_Ear_Fit_Jig"],
        ["VESA_Jig_M4_Bot_Docked", "VESA_100mm_Dual_Ear_Fit_Jig"],
    ])
    (out_dir / "verify_pairs.json").write_text(json.dumps(pairs, indent=2), encoding="utf-8")

    clearance_checks = [[name, "Feet_Pocket_Test_Block", 0.02] for name, _ in docked_feet]
    clearance_checks.extend([
        ["VESA_Gauge_M4_Screw_Docked", "VESA_M4_Slot_Width_Gauge", 0.14],
        ["VESA_Jig_M4_Top_Docked", "VESA_100mm_Dual_Ear_Fit_Jig", 0.14],
        ["VESA_Jig_M4_Bot_Docked", "VESA_100mm_Dual_Ear_Fit_Jig", 0.14],
    ])
    (out_dir / "verify_clearance.json").write_text(json.dumps(clearance_checks, indent=2), encoding="utf-8")

    # Verify solid top floor skin above Bay 2 (0.90 mm skin) and Bay 3 (1.00 mm skin)
    post_checks = [
        {"shell": "Feet_Pocket_Test_Block", "x": FOOT_POCKET_XS[1], "y": FOOT_POCKET_Y, "r": 4.00, "z0": 1.52, "z1": FLOOR_TH},
        {"shell": "Feet_Pocket_Test_Block", "x": FOOT_POCKET_XS[2], "y": FOOT_POCKET_Y, "r": 4.00, "z0": 1.42, "z1": FLOOR_TH},
    ]
    (out_dir / "verify_post_integrity.json").write_text(json.dumps(post_checks, indent=2), encoding="utf-8")

    print(f"Generated FCStd: {fcstd_path}")
    print(f"Generated STEP:  {step_path}")
    print(f"Exported STLs:   {stl_dir}")
    print(f"Exported STEPs:  {step_dir}")
    FreeCAD.closeDocument(doc.Name)
    return 0


if __name__ == "__main__":
    sys.exit(main())

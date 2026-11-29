#!/usr/bin/env python3
"""Parametric FreeCAD generator for the standalone Enclosure_Test_Prints library.

Consolidates the 2 existing enclosure fit-test coupons and adds dedicated test prints for:
- Snap-in enclosure feet (pocket test block + 95A TPU feet + rigid PLA/PETG/ABS/ASA feet,
  including a tool-free split-peg flex variant and corrected 0.80 mm peg height).
- BenQ / VESA 100x100 M4 adapter mount screw fitting (3-slot M4 width gauge + 100 mm dual-ear jig).
"""

from __future__ import annotations

import json
import math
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
    export_stl,
    make_female_pedestal,
    make_locking_plug,
    make_pin_socket_test_coupon,
    make_stacking_standoff,
    make_tpu_foot_and_cutter,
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

# Option A Rabbet & Y- Dovetail Constants (from RPi5 Monitor-Mount coupon)
RABBET_LIP_H = 2.50
RABBET_LIP_CHAMFER = 0.80
RABBET_AXIAL_CLR = 0.40
RABBET_SKIRT_TH = 1.90
DT_WING_W = 22.00
DT_DX = 5.00
DT_W_IN = 8.00
DT_W_OUT = 12.00

# Feet Test Kit Constants
FOOT_BLOCK_L = 56.00
FOOT_BLOCK_W = 22.00
FOOT_BLOCK_H = 4.80
FOOT_POCKET_Y = 11.00
FOOT_POCKET_XS = [11.00, 28.00, 45.00]
FOOT_PAD_H = 3.00
FOOT_PEG_H = 0.80               # Strictly < 0.90 mm peg bore above 1.00 mm cup!
FOOT_SEATED_DZ = -2.02          # Leaves 0.02 mm axial clearance under cup ceiling & 0.12 mm under peg bore

# VESA M4 Adapter Screw Test Constants
VESA_TH = 3.00
VESA_PITCH_Z = 100.00
VESA_SLOT_CANONICAL_W = 4.60
VESA_SLOT_DEPTH = 6.00
VESA_M4_SHANK_R = 2.00          # Dia 4.00 mm M4 screw shank
VESA_M4_HEAD_R = 5.75           # Dia 11.50 mm thumbscrew head


def make_box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> Part.Shape:
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, FreeCAD.Vector(x0, y0, z0))


# ---------------------------------------------------------------------------
# 1. Existing Test Prints (#1a, #1b, #2)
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
    """Exact replica of Fit_Test_Coupon from RPi5_P33_MonitorMount_Enclosure."""
    seg_w = 18.00
    base_floor_h = 2.40
    bar_corbel_h = 1.60
    bar_z_part = base_floor_h + bar_corbel_h
    bar_lip_h = RABBET_LIP_H

    bar_parts = [make_box(0.0, 3.0 * seg_w, -4.40, 0.40, 0.0, base_floor_h - 0.05)]
    for idx, clr in enumerate((0.25, 0.30, 0.35)):
        lip_th = WALL_TH + 1.60 - RABBET_SKIRT_TH - clr
        x0 = idx * seg_w + (0.20 if idx > 0 else 0.0)
        x1 = (idx + 1) * seg_w - (0.20 if idx < 2 else 0.0)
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
    for idx in range(3):
        cx = (idx + 0.5) * seg_w
        for n in range(idx + 1):
            nx = cx + (n - idx * 0.5) * 2.2 - 0.5
            rabbet_bar = rabbet_bar.cut(make_box(nx, nx + 1.0, -4.8, -3.7, -0.1, 1.5))
    rabbet_bar.translate(FreeCAD.Vector(0.0, 35.00, 0.0))

    gauge_w = 16.00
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
    gauge.translate(FreeCAD.Vector(60.00, 28.00, 0.0))

    pin_sock = make_pin_socket_test_coupon(
        bore_radii=(1.40, 1.50, 1.60),
        pin_radii=(1.00, 1.05),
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
# 2. NEW Test Print #3: Snap-In Feet Test Kit (Pocket Block + TPU + Rigid)
# ---------------------------------------------------------------------------
def build_feet_pocket_test_block() -> Part.Shape:
    """Build 3-pocket 2.40 mm Base floor coupon printed bottom-down for realistic bridging & skin."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    block = make_box(0.0, FOOT_BLOCK_L, 0.0, FOOT_BLOCK_W, 0.0, FOOT_BLOCK_H)
    # Top recess leaves an exact 2.40 mm solid floor surrounded by a 3.00 mm stiffening rim
    top_recess = make_box(3.0, FOOT_BLOCK_L - 3.0, 3.0, FOOT_BLOCK_W - 3.0, FLOOR_TH, FOOT_BLOCK_H + 0.5)
    block = block.cut(top_recess)

    pocket_specs = [
        # (cx, cup_r, peg_hole_r, entry_chamfer)
        (FOOT_POCKET_XS[0], 5.20, 2.20, 0.00),  # 1 notch: Canonical primitive pocket
        (FOOT_POCKET_XS[1], 5.20, 2.20, 0.40),  # 2 notches: Canonical + 0.40 mm entry chamfer
        (FOOT_POCKET_XS[2], 5.40, 2.40, 0.40),  # 3 notches: Relaxed pocket + 0.40 mm entry chamfer
    ]
    for idx, (cx, cup_r, peg_r, chamfer) in enumerate(pocket_specs):
        cutter, _ = make_tpu_foot_and_cutter(
            cx,
            FOOT_POCKET_Y,
            0.0,
            floor_th=FLOOR_TH,
            cup_r=cup_r,
            cup_depth=1.00,
            peg_hole_r=peg_r,
            peg_hole_depth=2.00,
        )
        if chamfer > 0:
            ch_cone = Part.makeCone(
                cup_r + chamfer, cup_r, chamfer, FreeCAD.Vector(cx, FOOT_POCKET_Y, 0.0), z_axis
            )
            ch_under = Part.makeCylinder(
                cup_r + chamfer, 0.10, FreeCAD.Vector(cx, FOOT_POCKET_Y, -0.10), z_axis
            )
            cutter = cutter.fuse(ch_cone).fuse(ch_under)
        block = block.cut(cutter)

        # 1, 2, or 3 identification notches along the front top rim (strictly above Z = 2.40)
        for n in range(idx + 1):
            nx = cx + (n - idx * 0.5) * 2.2 - 0.5
            block = block.cut(make_box(nx, nx + 1.0, -0.2, 1.4, 2.8, FOOT_BLOCK_H + 0.2))

    return block


def make_calibrated_foot(
    pad_r: float,
    peg_r: float,
    pad_chamfer: float,
    notch_count: int,
    split_slot: bool = False,
) -> Part.Shape:
    """Build one calibrated snap-in foot (3.00 mm pad + 0.80 mm peg seated inside 0.90 mm bore)."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    cyl_h = FOOT_PAD_H - pad_chamfer
    pad_cyl = Part.makeCylinder(pad_r, cyl_h, FreeCAD.Vector(0.0, 0.0, 0.0), z_axis)
    pad_top = Part.makeCone(
        pad_r, pad_r - pad_chamfer, pad_chamfer, FreeCAD.Vector(0.0, 0.0, cyl_h), z_axis
    )
    pad = pad_cyl.fuse(pad_top)

    # 0.80 mm peg above pad (0.45 mm straight + 0.35 mm tapered tip; overlaps pad 0.10 mm for clean fuse)
    peg_cyl = Part.makeCylinder(peg_r, 0.55, FreeCAD.Vector(0.0, 0.0, FOOT_PAD_H - 0.10), z_axis)
    peg_tip = Part.makeCone(
        peg_r,
        peg_r - 0.35,
        0.35,
        FreeCAD.Vector(0.0, 0.0, FOOT_PAD_H + 0.45),
        z_axis,
    )
    foot = pad.fuse(peg_cyl).fuse(peg_tip)

    if split_slot:
        # 0.80 mm central kerf strictly inside pad diameter, extending 1.20 mm into pad for flex prongs
        slot_span_y = peg_r + 0.30
        flex_slot = make_box(-0.40, 0.40, -slot_span_y, slot_span_y, 1.80, FOOT_PAD_H + FOOT_PEG_H + 0.20)
        foot = foot.cut(flex_slot)

    # Radial identification ticks on the -Y bottom outer rim (Z = 0..1.00 mm, well below cup seating)
    for n in range(notch_count):
        ang_deg = (n - (notch_count - 1) * 0.5) * 16.0
        tick = make_box(-0.40, 0.40, -pad_r - 0.50, -pad_r + 0.80, -0.10, 1.00)
        tick.rotate(FreeCAD.Vector(0.0, 0.0, 0.0), z_axis, ang_deg)
        foot = foot.cut(tick)

    return foot


def build_tpu_feet_test_plate() -> tuple[Part.Shape, dict[str, Part.Shape]]:
    """Build 3 marked 95A TPU snap-in feet (Tight, Nominal, Loose)."""
    specs = [
        ("Foot_TPU_Tight", 5.05, 2.10, 1, 0.0),
        ("Foot_TPU_Nominal", 5.00, 2.05, 2, 14.0),
        ("Foot_TPU_Loose", 4.925, 1.975, 3, 28.0),
    ]
    singles: dict[str, Part.Shape] = {}
    plate_parts = []
    for name, pad_r, peg_r, notches, dx in specs:
        f = make_calibrated_foot(pad_r, peg_r, pad_chamfer=0.40, notch_count=notches, split_slot=False)
        singles[name] = f
        fc = f.copy()
        fc.translate(FreeCAD.Vector(dx, 0.0, 0.0))
        plate_parts.append(fc)

    plate = plate_parts[0]
    for p in plate_parts[1:]:
        plate = plate.fuse(p)
    return plate, singles


def build_rigid_feet_test_plate() -> tuple[Part.Shape, dict[str, Part.Shape]]:
    """Build 4 marked rigid PLA/PETG/ABS feet (3 solid press/glue + 1 split-peg flex)."""
    specs = [
        ("Foot_Rigid_Snug", 4.95, 1.975, 1, False, 0.0),
        ("Foot_Rigid_Nominal", 4.90, 1.925, 2, False, 14.0),
        ("Foot_Rigid_Loose", 4.825, 1.85, 3, False, 28.0),
        ("Foot_Rigid_Split", 4.90, 2.05, 4, True, 42.0),
    ]
    singles: dict[str, Part.Shape] = {}
    plate_parts = []
    for name, pad_r, peg_r, notches, split, dx in specs:
        f = make_calibrated_foot(pad_r, peg_r, pad_chamfer=0.50, notch_count=notches, split_slot=split)
        singles[name] = f
        fc = f.copy()
        fc.translate(FreeCAD.Vector(dx, 0.0, 0.0))
        plate_parts.append(fc)

    plate = plate_parts[0]
    for p in plate_parts[1:]:
        plate = plate.fuse(p)
    return plate, singles


# ---------------------------------------------------------------------------
# 3. NEW Test Print #4: VESA 100x100 M4 Adapter Screw Fitting Test Kit
# ---------------------------------------------------------------------------
def build_vesa_m4_slot_width_gauge() -> Part.Shape:
    """Build 3-bay M4 U-slot width gauge (4.30 / 4.60 / 5.00 mm) with 15 mm step-out walls."""
    y_axis = FreeCAD.Vector(0, 1, 0)
    gauge = make_box(0.0, 54.0, 0.0, VESA_TH, 0.0, 14.0)

    # 3 perpendicular 15.00 mm step-out walls at X = 15..18, 33..36, 51..54 (6.00 mm clear of screw CL)
    wall_xs = [15.0, 33.0, 51.0]
    for idx, xw in enumerate(wall_xs):
        wall = make_box(xw, xw + VESA_TH, 0.0, 15.0, 0.0, 14.0)
        gauge = gauge.fuse(wall)
        # 1, 2, 3 top-edge identification notches cut across the 3.0 mm wall thickness
        for k in range(idx + 1):
            yc = 8.0 + (k - idx * 0.5) * 2.5 - 0.6
            notch = make_box(xw - 0.5, xw + VESA_TH + 0.5, yc, yc + 1.2, 12.0, 14.5)
            gauge = gauge.cut(notch)

    # 3 upward-opening M4 U-slots centered at X = 9.0, 27.0, 45.0, seat Z = 8.00 (6.00 mm drop)
    slot_specs = [(9.0, 4.30), (27.0, 4.60), (45.0, 5.00)]
    for cx, slot_w in slot_specs:
        r = slot_w / 2.0
        rect = make_box(cx - r, cx + r, -0.5, VESA_TH + 0.5, 8.00, 14.5)
        arc = Part.makeCylinder(r, VESA_TH + 1.0, FreeCAD.Vector(cx, -0.5, 8.00), y_axis)
        gauge = gauge.cut(rect).cut(arc)

    return gauge


def build_vesa_100mm_dual_ear_fit_jig() -> Part.Shape:
    """Build exact 1:1 100.00 mm pitch BenQ PD2720U dual-ear spine + 15 mm step-out in print pose."""
    # Build in exact docked coordinates from RPi5_P33_MonitorMount_Enclosure
    x_plate_out = -23.50
    x_plate_in = x_plate_out + VESA_TH      # -20.50
    x_step_in = x_plate_out + 15.00         # -8.50

    y_ear_min = -37.00
    y_ear_max = -19.00
    y_screw = -28.00
    y_step_wall_min = y_ear_max - VESA_TH   # -22.00

    z_top = 44.30
    z_top_screw = 36.30
    z_top_ear_bot = z_top_screw - 6.00      # 30.30
    z_bot_screw = z_top_screw - VESA_PITCH_Z  # -63.70
    z_bot_ear_bot = z_bot_screw - 6.00      # -69.70
    z_bot_ear_top = z_bot_screw + 8.00      # -55.70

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
    # Rotate -90 deg around Y and translate so ear back face sits flat at Z = 0.00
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
    stl_dir.mkdir(parents=True, exist_ok=True)

    doc = FreeCAD.newDocument("Enclosure_Test_Prints")

    # 1. Existing Test Prints
    pin_socket_coupon = make_pin_socket_test_coupon(
        bore_radii=(1.40, 1.50, 1.60),
        pin_radii=(1.00, 1.05),
        sock_depth=SOCK_DEPTH,
        pin_total_h=PI5_PCB_TH + PIN_ENGAGE,
    )
    example_stack = build_example_test_stack_plate()
    combined_coupon = build_combined_fit_test_coupon()

    # 2. NEW Feet Test Kit
    feet_block = build_feet_pocket_test_block()
    tpu_feet_plate, tpu_singles = build_tpu_feet_test_plate()
    rigid_feet_plate, rigid_singles = build_rigid_feet_test_plate()

    # 3. NEW VESA 100x100 M4 Screw Fitting Test Kit
    vesa_gauge = build_vesa_m4_slot_width_gauge()
    vesa_dual_jig = build_vesa_100mm_dual_ear_fit_jig()

    # Add printable test objects & assert flatness + manifold validity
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
        export_stl(shp, str(stl_dir / f"{name}.stl"))

    # 4. Docked Verification Objects (stored in .FCStd only, not exported as STLs)
    def _dock_foot(foot_shp: Part.Shape, pocket_x: float) -> Part.Shape:
        f = foot_shp.copy()
        f.translate(FreeCAD.Vector(pocket_x, FOOT_POCKET_Y, FOOT_SEATED_DZ))
        return f

    docked_feet = [
        ("Foot_TPU_Tight_Docked", _dock_foot(tpu_singles["Foot_TPU_Tight"], FOOT_POCKET_XS[0])),
        ("Foot_TPU_Nominal_Docked", _dock_foot(tpu_singles["Foot_TPU_Nominal"], FOOT_POCKET_XS[1])),
        ("Foot_Rigid_Nominal_Docked", _dock_foot(rigid_singles["Foot_Rigid_Nominal"], FOOT_POCKET_XS[0])),
        ("Foot_Rigid_Split_Docked", _dock_foot(rigid_singles["Foot_Rigid_Split"], FOOT_POCKET_XS[2])),
        ("Foot_Rigid_Split_Pocket1_Docked", _dock_foot(rigid_singles["Foot_Rigid_Split"], FOOT_POCKET_XS[0])),
    ]
    for name, shp in docked_feet:
        doc.addObject("Part::Feature", name).Shape = shp

    m4_gauge_screw = make_m4_thumbscrew_mockup(axis="y")
    m4_gauge_screw.translate(FreeCAD.Vector(27.0, 0.0, 8.00))
    doc.addObject("Part::Feature", "VESA_Gauge_M4_Screw_Docked").Shape = m4_gauge_screw

    m4_jig_top = make_m4_thumbscrew_mockup(axis="z")
    m4_jig_top.translate(FreeCAD.Vector(8.00, 9.00, 0.0))
    doc.addObject("Part::Feature", "VESA_Jig_M4_Top_Docked").Shape = m4_jig_top

    m4_jig_bot = make_m4_thumbscrew_mockup(axis="z")
    m4_jig_bot.translate(FreeCAD.Vector(108.00, 9.00, 0.0))
    doc.addObject("Part::Feature", "VESA_Jig_M4_Bot_Docked").Shape = m4_jig_bot

    doc.recompute()

    # Save .FCStd LAST after all parts exist
    fcstd_path = out_dir / "Enclosure_Test_Prints.FCStd"
    doc.saveAs(str(fcstd_path))

    step_path = out_dir / "Enclosure_Test_Prints_Assembly.step"
    Part.export(step_objs, str(step_path))

    # Write verification specs
    pairs = [[name, "Feet_Pocket_Test_Block"] for name, _ in docked_feet]
    pairs.extend([
        ["VESA_Gauge_M4_Screw_Docked", "VESA_M4_Slot_Width_Gauge"],
        ["VESA_Jig_M4_Top_Docked", "VESA_100mm_Dual_Ear_Fit_Jig"],
        ["VESA_Jig_M4_Bot_Docked", "VESA_100mm_Dual_Ear_Fit_Jig"],
    ])
    (out_dir / "verify_pairs.json").write_text(json.dumps(pairs, indent=2), encoding="utf-8")

    clearance_checks = [
        ["Foot_TPU_Tight_Docked", "Feet_Pocket_Test_Block", 0.02],
        ["Foot_TPU_Nominal_Docked", "Feet_Pocket_Test_Block", 0.02],
        ["Foot_Rigid_Nominal_Docked", "Feet_Pocket_Test_Block", 0.02],
        ["Foot_Rigid_Split_Docked", "Feet_Pocket_Test_Block", 0.02],
        ["Foot_Rigid_Split_Pocket1_Docked", "Feet_Pocket_Test_Block", 0.02],
        ["VESA_Gauge_M4_Screw_Docked", "VESA_M4_Slot_Width_Gauge", 0.24],
        ["VESA_Jig_M4_Top_Docked", "VESA_100mm_Dual_Ear_Fit_Jig", 0.24],
        ["VESA_Jig_M4_Bot_Docked", "VESA_100mm_Dual_Ear_Fit_Jig", 0.24],
    ]
    (out_dir / "verify_clearance.json").write_text(json.dumps(clearance_checks, indent=2), encoding="utf-8")

    post_checks = [
        {"shell": "Feet_Pocket_Test_Block", "x": cx, "y": FOOT_POCKET_Y, "r": 2.00, "z0": 1.92, "z1": FLOOR_TH}
        for cx in FOOT_POCKET_XS
    ]
    (out_dir / "verify_post_integrity.json").write_text(json.dumps(post_checks, indent=2), encoding="utf-8")

    print(f"Generated FCStd: {fcstd_path}")
    print(f"Generated STEP:  {step_path}")
    print(f"Exported STLs:   {stl_dir}")
    FreeCAD.closeDocument(doc.Name)
    return 0


if __name__ == "__main__":
    sys.exit(main())

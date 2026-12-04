#!/usr/bin/env python3
"""Parametric FreeCAD generator for the standalone Enclosure_Test_Prints library (v3).

Consolidates the 2 existing enclosure fit-test coupons and adds print-calibrated test prints for:
- Extended pin/socket coupon: Dia 2.80/3.00/3.20 mm bores + 11 pins (Dia 2.00..3.00 mm).
- 5-step Option A rabbet coupon: 1.85 / 1.80 / 1.75 / 1.95 / 2.10 mm lips (0.25..0.00 mm clearance).
- 11-step Y- dovetail coupon: unchanged female wing + 11 progressively tighter male rail stubs (w_out 11.20..12.20 mm).
- Flush Dovetail Locking-Pin Calibration Set: Coupon_Dovetail_Socket_Set (3x Y+ wings with horizontal
  Dia 2.80/3.00/3.20 blind sockets), Coupon_Dovetail_Key_Set (3x keys with flush stadium tweezer pocket
  and Dia 2.90/3.10/3.30 through-bores), and Coupon_Tweezer_Pins_11x (11x Dia 2.00..3.00 pins on labeled rail).
- Support-free 3-design snap-in feet test kit (Bay 1 Through-Floor Snap-Hole, Bay 2 Tapered
  Dovetail Cup, Bay 3 Flat Cup / Silicone Bumper Seat) for both 95A TPU and rigid PLA/PETG/ABS.
- BenQ / VESA 100x100 M4 adapter screw fitting (4.30/4.60/5.00 mm width gauge + 100 mm dual-ear jig).

Locked 2026-12-04 PLA-HW Fit-Test Winners (`MATERIAL_PROFILES["pla_hw"]` default in `enclosure_primitives.py`):
- Sliding dovetail key (5-notch stub in 8<->12 mm canonical track): w_outer = 11.60 mm (w_inner = 7.60 mm, tol_k = 0.20 mm, tol_y = 0.30 mm).
- Flush tweezer-grab dovetail locking pin: Dia 2.80 mm horizontal wall socket (Dia 3.80 x 1.00 mm funnel),
  Dia 2.90 mm key through-bore (Dia 3.90 x 1.00 mm funnel + 4.80 x 8.00 x 2.00 mm stadium pocket),
  Dia 2.50 x 6.50 mm pin shaft (8.50 mm total, 4.40 x 3.00 x 2.00 mm stadium head, 0.40 mm collar, 1.20 mm cone).
- Standoff / PCB alignment stack: Dia 2.80 x 6.00 mm socket (Dia 3.80 x 1.00 mm funnel) + Dia 2.60 mm pin
  with <= Dia 2.68 mm (R <= 1.34 mm) M2.5 pass-through root-collar guardrail inside Dia 2.75 mm PCB holes.
- Note: All multi-diameter sweep coupons are intentionally preserved for future PETG / ABS / ASA calibration
  (`MATERIAL_PROFILES["engineering_polymer"]`, UNTESTED / PENDING FIT-TEST).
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
    make_dovetail_wing,
    make_female_pedestal,
    make_female_pocket,
    make_locking_plug,
    make_pin,
    make_stacking_standoff,
)


@dataclass(frozen=True)
class Params:
    """Single source of truth for the Flush Dovetail Locking-Pin Calibration Set (mm)."""

    socket_bore_ds: tuple[float, ...] = (2.80, 3.00, 3.20)
    key_bore_oversize: float = 0.10
    pin_shaft_ds: tuple[float, ...] = (
        2.00, 2.10, 2.20, 2.30, 2.40, 2.50, 2.60, 2.70, 2.80, 2.90, 3.00
    )

    # Socket block & canonical Polo-Home Y+ wing
    wall_th: float = 2.40
    boss_corbel_th: float = 2.00
    boss_rear_backing: float = 1.00
    socket_bore_depth: float = 4.40
    wing_w: float = 22.00
    wing_dx: float = 5.00
    wing_w_inner: float = 8.00
    wing_w_outer: float = 12.00
    wing_stop_h: float = 2.40
    wing_h: float = 20.00
    wing_pitch_x: float = 26.00
    wing_margin_x: float = 4.00

    # Key & flush stadium tweezer pocket
    key_len: float = 20.00
    key_tol_k: float = 0.40
    key_tol_y: float = 0.30
    key_chamfer: float = 0.80
    pocket_w: float = 4.80
    pocket_l: float = 8.00
    pocket_d: float = 2.00

    # Uniform tweezer-grab stadium head
    head_w: float = 4.40
    head_th: float = 3.00
    head_h: float = 2.00

    # Canonical conical engagement & pin geometry
    pin_shaft_len: float = 6.50
    funnel_oversize_d: float = 1.00
    funnel_h: float = 1.00
    pin_tip_cone_h: float = 1.20
    pin_tip_d_reduction: float = 1.00
    pin_collar_h: float = 0.40

    # Labeled pin carrier rail
    pin_pitch_x: float = 10.00
    rail_h: float = 1.20
    rail_d: float = 7.50
    tab_w: float = 0.80
    tab_h: float = 0.40
    label_depth: float = 0.50

    @property
    def key_bore_ds(self) -> tuple[float, ...]:
        return tuple(round(d + self.key_bore_oversize, 3) for d in self.socket_bore_ds)

    @property
    def boss_total_th(self) -> float:
        return self.socket_bore_depth + self.boss_rear_backing

    @property
    def socket_z(self) -> float:
        return (self.wing_stop_h + self.wing_h) / 2.0

    @property
    def key_depth(self) -> float:
        return self.wing_dx - self.key_tol_y

    @property
    def key_bore_y(self) -> float:
        return self.socket_z - self.wing_stop_h


PARAMS = Params()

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
EXTENDED_PIN_RADII = (1.00, 1.05, 1.10, 1.15, 1.20, 1.25, 1.30, 1.35, 1.40, 1.45, 1.50)

# Option A Rabbet & Y- Dovetail Constants
RABBET_LIP_H = 2.50
RABBET_LIP_CHAMFER = 0.80
RABBET_AXIAL_CLR = 0.40
RABBET_SKIRT_TH = 1.90
DT_WING_W = 22.00
DT_DX = 5.00
DT_W_IN = 8.00
DT_W_OUT = 12.00
DOVETAIL_MALE_SPECS = (
    (0.40, 0.30),   # Row A #1: w_in=7.20, w_out=11.20 (~0.2600 mm min clr)
    (0.35, 0.275),  # Row A #2: w_in=7.30, w_out=11.30 (~0.2228 mm min clr)
    (0.30, 0.25),   # Row A #3: w_in=7.40, w_out=11.40 (~0.1857 mm min clr)
    (0.25, 0.20),   # Row A #4: w_in=7.50, w_out=11.50 (~0.1578 mm min clr)
    (0.20, 0.15),   # Row A #5: w_in=7.60, w_out=11.60 (~0.1300 mm min clr)
    (0.15, 0.10),   # Row A #6: w_in=7.70, w_out=11.70 (~0.1000 mm min clr)
    (0.10, 0.10),   # Row B #1: w_in=7.80, w_out=11.80 (~0.0557 mm min clr)
    (0.05, 0.10),   # Row B #2: w_in=7.90, w_out=11.90 (~0.0093 mm min clr)
    (0.00, 0.10),   # Row B #3: w_in=8.00, w_out=12.00 (nominal line-to-line / tight test)
    (-0.05, 0.10),  # Row B #4: w_in=8.10, w_out=12.10 (+0.10 mm oversize interference test)
    (-0.10, 0.10),  # Row B #5: w_in=8.20, w_out=12.20 (+0.20 mm oversize interference test)
)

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


def build_pin_socket_test_coupon(
    bore_radii: tuple[float, ...] = EXTENDED_BORE_RADII,
    pin_radii: tuple[float, ...] = EXTENDED_PIN_RADII,
    sock_depth: float = SOCK_DEPTH,
    pin_total_h: float = PI5_PCB_TH + PIN_ENGAGE,
) -> Part.Shape:
    """Build v3 FDM fit-test plate: 3 marked female bores + 2-row grid of marked male test pins."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    block_l, block_w, block_h = 46.0, 16.0, 7.5
    block = make_box(0.0, block_l, 0.0, block_w, 0.0, block_h)

    for idx, br in enumerate(bore_radii):
        cx = 10.0 + idx * 13.0
        cy = block_w / 2.0
        pocket = make_female_pocket(
            0.0, 0.0, 0.0, depth=sock_depth, bore_r=br, funnel_r=br + 0.50, funnel_h=1.00
        )
        pocket.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
        pocket.translate(FreeCAD.Vector(cx, cy, block_h))
        block = block.cut(pocket)
        for n in range(idx + 1):
            nx = cx + (n - idx * 0.5) * 2.2 - 0.5
            block = block.cut(make_box(nx, nx + 1.0, -0.2, 1.3, block_h - 1.5, block_h + 0.5))

    combined = block
    cap_r = 3.20
    cap_h = 2.00
    tip_r = 0.55
    cone_h = 1.20

    for idx, pr in enumerate(pin_radii):
        row = idx // 6
        col = idx % 6
        px = 4.0 + col * 8.5
        py = -10.0 - row * 9.0
        cap = Part.makeCylinder(cap_r, cap_h, FreeCAD.Vector(px, py, 0.0), z_axis)

        if row == 1:
            keyway = make_box(-1.00, 1.00, cap_r - 0.85, cap_r + 0.40, -0.10, cap_h + 0.20)
            keyway.translate(FreeCAD.Vector(px, py, 0.0))
            cap = cap.cut(keyway)

        for n in range(col + 1):
            ang = (n - col * 0.5) * 26.0
            notch = make_box(-0.35, 0.35, -cap_r - 0.40, -cap_r + 0.70, -0.10, cap_h + 0.10)
            notch.rotate(FreeCAD.Vector(0.0, 0.0, 0.0), z_axis, ang)
            notch.translate(FreeCAD.Vector(px, py, 0.0))
            cap = cap.cut(notch)

        if pr < 1.35:
            pin = make_pin(
                px,
                py,
                cap_h,
                total_h=pin_total_h,
                pin_r=pr,
                collar_r=min(pr + 0.20, 1.35),
                collar_h=0.35,
                tip_r=tip_r,
                cone_h=cone_h,
            )
        else:
            shaft_h = pin_total_h - cone_h
            shaft = Part.makeCylinder(pr, shaft_h, FreeCAD.Vector(px, py, cap_h), z_axis)
            cone = Part.makeCone(
                pr, tip_r, cone_h, FreeCAD.Vector(px, py, cap_h + shaft_h), z_axis
            )
            pin = shaft.fuse(cone)

        combined = combined.fuse(cap).fuse(pin)

    return combined


def _make_dovetail_male_prism(
    height: float,
    w_inner: float = DT_W_IN,
    w_outer: float = DT_W_OUT,
    dx_wing: float = DT_DX,
    tol_k: float = 0.40,
    tol_y: float = 0.30,
    top_chamfer: float = 0.80,
) -> Part.Shape:
    """Build a vertical male dovetail rail section centered at X=0 in local Y=[tol_y..dx_wing-tol_y]."""
    half_in = (w_inner - 2.0 * tol_k) / 2.0
    half_out = (w_outer - 2.0 * tol_k) / 2.0
    y_outer_face = dx_wing - tol_y
    y_neck_face = tol_y
    y_embed = -tol_y - 0.10

    pts = [
        FreeCAD.Vector(-half_in, y_embed, 0.0),
        FreeCAD.Vector(-half_in, y_neck_face, 0.0),
        FreeCAD.Vector(-half_out, y_outer_face, 0.0),
        FreeCAD.Vector(half_out, y_outer_face, 0.0),
        FreeCAD.Vector(half_in, y_neck_face, 0.0),
        FreeCAD.Vector(half_in, y_embed, 0.0),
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


def _make_dovetail_male_stub(
    tol_k: float,
    tol_y: float,
    notch_count: int,
    stepped_back: bool = False,
    height: float = 15.00,
) -> Part.Shape:
    """Build a standalone male dovetail rail stub with 1..N top-back notches and optional corner steps."""
    rail_stub_back = make_box(-8.00, 8.00, -tol_y - 3.00, -tol_y, 0.0, height)
    rail_stub_male = _make_dovetail_male_prism(
        height=height, tol_k=tol_k, tol_y=tol_y, top_chamfer=0.80
    )
    stub = rail_stub_back.fuse(rail_stub_male)
    if stepped_back:
        stub = stub.cut(make_box(-8.20, -6.00, -tol_y - 3.20, -tol_y - 1.60, -0.10, height + 0.10))
        stub = stub.cut(make_box(6.00, 8.20, -tol_y - 3.20, -tol_y - 1.60, -0.10, height + 0.10))
    for n in range(notch_count):
        nx = (n - (notch_count - 1) * 0.5) * 2.20 - 0.50
        stub = stub.cut(
            make_box(nx, nx + 1.00, -tol_y - 3.20, -tol_y - 1.80, height - 2.00, height + 0.20)
        )
    return stub


def build_combined_fit_test_coupon() -> tuple[Part.Shape, Part.Shape, list[tuple[str, Part.Shape]]]:
    """Combined Fit_Test_Coupon v3:
    - 5-step Option A rabbet bar (1.85 / 1.80 / 1.75 / 1.95 / 2.10 mm lips, 1..5 notches) + Lid gauge
    - Extended Pin/Socket strip (Dia 2.80/3.00/3.20 bores + 11 pins Dia 2.00..3.00 mm in 2 rows)
    - Unchanged 15 mm tall Y- dovetail wing + 11 progressively tighter male rail stubs (w_out 11.20..12.20 mm).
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

    pin_sock = build_pin_socket_test_coupon(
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
    wing_local = wing_block.cut(wing_slot)
    wing_assembly = wing_local.copy()
    wing_assembly.translate(FreeCAD.Vector(54.00, 16.00, 0.0))

    positive_clearance_stubs_local: list[tuple[str, Part.Shape]] = []
    stub_parts: list[Part.Shape] = []
    for idx, (tol_k, tol_y) in enumerate(DOVETAIL_MALE_SPECS):
        row = idx // 6
        col = idx % 6
        stepped_back = row == 1
        stub_local = _make_dovetail_male_stub(
            tol_k=tol_k,
            tol_y=tol_y,
            notch_count=col + 1,
            stepped_back=stepped_back,
            height=15.00,
        )
        if idx < 8:
            positive_clearance_stubs_local.append((f"Dovetail_Male_{idx + 1}_Docked", stub_local))
        cx = 8.0 + col * 20.0
        y_back = -24.00 if row == 0 else -35.50
        stub_placed = stub_local.copy()
        stub_placed.translate(FreeCAD.Vector(cx, y_back + tol_y + 3.00, 0.0))
        stub_parts.append(stub_placed)

    sub_parts = [rabbet_bar, gauge, pin_sock, wing_assembly, *stub_parts]
    combined = sub_parts[0]
    for p in sub_parts[1:]:
        combined = combined.fuse(p)

    expected_vol = sum(p.Volume for p in sub_parts)
    assert abs(combined.Volume - expected_vol) < 1e-2, (
        f"Combined coupon sub-part overlap detected: fused={combined.Volume:.4f}, sum={expected_vol:.4f}"
    )

    return combined, wing_local, positive_clearance_stubs_local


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


# ---------------------------------------------------------------------------
# 4. Flush Dovetail Locking-Pin Calibration Set
# ---------------------------------------------------------------------------
def _find_label_font() -> str:
    """Locate a portable TrueType font for debossed calibration labels."""
    windir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    candidates = [
        os.environ.get("ENCLOSURE_LABEL_FONT", ""),
        str(windir / "arialbd.ttf"),
        str(windir / "arial.ttf"),
        str(windir / "consolab.ttf"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
    ]
    for path in candidates:
        if path and Path(path).is_file():
            return path
    raise FileNotFoundError("No suitable TTF label font found; set ENCLOSURE_LABEL_FONT.")


def _make_text_solid(text: str, size: float, depth: float) -> Part.Shape:
    """Build a valid extruded 3D text solid centered at X=0, Y=0 with Z=[0..depth]."""
    wire_groups = Part.makeWireString(text, _find_label_font(), size, 0.0)
    solids = []
    for wires in wire_groups:
        if not wires:
            continue
        face = Part.makeFace(wires, "Part::FaceMakerBullseye")
        solids.append(face.extrude(FreeCAD.Vector(0.0, 0.0, depth)))
    if not solids:
        raise ValueError(f"Failed to generate text geometry for {text!r}")
    comp = Part.Compound(solids)
    bb = comp.BoundBox
    comp.translate(FreeCAD.Vector(-(bb.XMin + bb.XMax) / 2.0, -(bb.YMin + bb.YMax) / 2.0, -bb.ZMin))
    return comp


def _make_stadium_prism(length_x: float, width_y: float, height_z: float) -> Part.Shape:
    """Build a centered stadium prism [length_x x width_y x height_z] along Z=[0..height_z]."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    if length_x >= width_y:
        r = width_y / 2.0
        half_flat = (length_x - width_y) / 2.0
        parts = [
            Part.makeCylinder(r, height_z, FreeCAD.Vector(-half_flat, 0.0, 0.0), z_axis),
            Part.makeCylinder(r, height_z, FreeCAD.Vector(half_flat, 0.0, 0.0), z_axis),
        ]
        if half_flat > 1e-4:
            parts.append(make_box(-half_flat, half_flat, -r, r, 0.0, height_z))
    else:
        r = length_x / 2.0
        half_flat = (width_y - length_x) / 2.0
        parts = [
            Part.makeCylinder(r, height_z, FreeCAD.Vector(0.0, -half_flat, 0.0), z_axis),
            Part.makeCylinder(r, height_z, FreeCAD.Vector(0.0, half_flat, 0.0), z_axis),
        ]
        if half_flat > 1e-4:
            parts.append(make_box(-r, r, -half_flat, half_flat, 0.0, height_z))
    shp = parts[0]
    for part in parts[1:]:
        shp = shp.fuse(part)
    return shp


def build_coupon_dovetail_socket_set(p: Params = PARAMS) -> Part.Shape:
    """Build upright 20 mm wall + 45-deg corbeled boss with 3 Y+ wings and horizontal blind bores."""
    n_wings = len(p.socket_bore_ds)
    total_x = 2.0 * p.wing_margin_x + (n_wings - 1) * p.wing_pitch_x + p.wing_w
    y_boss = -p.boss_total_th
    z_corbel_bot = p.wing_stop_h + 0.80
    z_corbel_top = z_corbel_bot + (p.boss_total_th - p.wall_th)

    yz_pts = [
        FreeCAD.Vector(0.0, 0.0, 0.0),
        FreeCAD.Vector(0.0, -p.wall_th, 0.0),
        FreeCAD.Vector(0.0, -p.wall_th, z_corbel_bot),
        FreeCAD.Vector(0.0, y_boss, z_corbel_top),
        FreeCAD.Vector(0.0, y_boss, p.wing_h),
        FreeCAD.Vector(0.0, 0.0, p.wing_h),
    ]
    yz_pts.append(yz_pts[0])
    block = Part.Face(Part.makePolygon(yz_pts)).extrude(FreeCAD.Vector(total_x, 0.0, 0.0))

    y_neg = FreeCAD.Vector(0, -1, 0)
    wing_centers = [p.wing_margin_x + p.wing_w / 2.0 + i * p.wing_pitch_x for i in range(n_wings)]
    for xc, bore_d in zip(wing_centers, p.socket_bore_ds):
        wing = make_dovetail_wing(
            xc,
            y_wall=0.0,
            side=1,
            z_wing_min=0.0,
            z_slot_min=p.wing_stop_h,
            z_top=p.wing_h,
            w_wing_x=p.wing_w,
            dx_wing=p.wing_dx,
            w_inner=p.wing_w_inner,
            w_outer=p.wing_w_outer,
        )
        block = block.fuse(wing)

        bore_r = bore_d / 2.0
        funnel_r = bore_r + p.funnel_oversize_d / 2.0
        bore_cyl = Part.makeCylinder(
            bore_r, p.socket_bore_depth + 0.20, FreeCAD.Vector(xc, 0.20, p.socket_z), y_neg
        )
        funnel = Part.makeCone(
            funnel_r, bore_r, p.funnel_h, FreeCAD.Vector(xc, 0.0, p.socket_z), y_neg
        )
        mouth = Part.makeCylinder(funnel_r, 0.20, FreeCAD.Vector(xc, 0.20, p.socket_z), y_neg)
        block = block.cut(bore_cyl.fuse(funnel).fuse(mouth))

        backing_probe = Part.makeCylinder(
            2.00, p.boss_rear_backing - 0.04, FreeCAD.Vector(xc, y_boss, p.socket_z), FreeCAD.Vector(0, 1, 0)
        )
        assert backing_probe.cut(block).Volume <= 1e-4, (
            f"Insufficient rear backing behind Ø{bore_d:.2f} mm socket bore"
        )

        lbl = _make_text_solid(f"{bore_d:.1f}", size=3.80, depth=0.70)
        lbl.translate(FreeCAD.Vector(xc, y_boss / 2.0, p.wing_h - 0.50))
        block = block.cut(lbl)

    return block


def build_coupon_dovetail_key_set(p: Params = PARAMS) -> tuple[Part.Shape, list[Part.Shape]]:
    """Build 3x support-free flat dovetail keys with flush stadium tweezer pocket & entry funnels."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    half_out = (p.wing_w_outer - 2.0 * p.key_tol_k) / 2.0
    half_in = (p.wing_w_inner - 2.0 * p.key_tol_k) / 2.0
    xz_pts = [
        FreeCAD.Vector(-half_out, 0.0, 0.0),
        FreeCAD.Vector(half_out, 0.0, 0.0),
        FreeCAD.Vector(half_in, 0.0, p.key_depth),
        FreeCAD.Vector(-half_in, 0.0, p.key_depth),
    ]
    xz_pts.append(xz_pts[0])

    key_locals: list[Part.Shape] = []
    placed_keys: list[Part.Shape] = []
    pitch_x = 16.00

    for idx, key_bore_d in enumerate(p.key_bore_ds):
        key = Part.Face(Part.makePolygon(xz_pts)).extrude(FreeCAD.Vector(0.0, p.key_len, 0.0))
        bot_edges = [
            e for e in key.Edges
            if abs(e.BoundBox.YMin) < 0.01 and abs(e.BoundBox.YMax) < 0.01
        ]
        if bot_edges and p.key_chamfer > 0:
            key = key.makeChamfer(p.key_chamfer, bot_edges)

        pocket_floor_z = p.key_depth - p.pocket_d
        pocket = _make_stadium_prism(p.pocket_w, p.pocket_l, p.pocket_d + 0.30)
        pocket.translate(FreeCAD.Vector(0.0, p.key_bore_y, pocket_floor_z))
        key = key.cut(pocket)

        bore_r = key_bore_d / 2.0
        funnel_r = bore_r + p.funnel_oversize_d / 2.0
        through_bore = Part.makeCylinder(
            bore_r, pocket_floor_z + 0.40, FreeCAD.Vector(0.0, p.key_bore_y, -0.20), z_axis
        )
        funnel = Part.makeCone(
            bore_r,
            funnel_r,
            p.funnel_h,
            FreeCAD.Vector(0.0, p.key_bore_y, pocket_floor_z - p.funnel_h),
            z_axis,
        )
        mouth = Part.makeCylinder(
            funnel_r, 0.25, FreeCAD.Vector(0.0, p.key_bore_y, pocket_floor_z), z_axis
        )
        key = key.cut(through_bore.fuse(funnel).fuse(mouth))

        end_lbl = _make_text_solid(f"{key_bore_d:.1f}", size=2.80, depth=0.65)
        end_lbl.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 90.0)
        end_lbl.translate(FreeCAD.Vector(0.0, p.key_len + 0.20, 2.15))
        key = key.cut(end_lbl)

        top_lbl = _make_text_solid(f"{key_bore_d:.1f}", size=3.00, depth=0.60)
        top_lbl.translate(FreeCAD.Vector(0.0, 16.40, p.key_depth - 0.40))
        key = key.cut(top_lbl)

        key_locals.append(key)
        placed = key.copy()
        placed.translate(FreeCAD.Vector(half_out + idx * pitch_x, 0.0, 0.0))
        placed_keys.append(placed)

    combined = placed_keys[0]
    for pk in placed_keys[1:]:
        combined = combined.fuse(pk)

    expected_vol = sum(pk.Volume for pk in placed_keys)
    assert abs(combined.Volume - expected_vol) < 1e-2, "Key set spacing overlap detected"
    return combined, key_locals


def _make_stadium_wire(length_x: float, width_y: float, z: float) -> Part.Wire:
    """Build a closed XY stadium (or circle) wire at height Z."""
    if length_x <= width_y + 1e-4:
        return Part.Wire([Part.makeCircle(length_x / 2.0, FreeCAD.Vector(0.0, 0.0, z))])
    r = width_y / 2.0
    half_flat = (length_x - width_y) / 2.0
    z_axis = FreeCAD.Vector(0, 0, 1)
    e1 = Part.makeLine(FreeCAD.Vector(-half_flat, -r, z), FreeCAD.Vector(half_flat, -r, z))
    a1 = Part.makeCircle(r, FreeCAD.Vector(half_flat, 0.0, z), z_axis, -90.0, 90.0)
    e2 = Part.makeLine(FreeCAD.Vector(half_flat, r, z), FreeCAD.Vector(-half_flat, r, z))
    a2 = Part.makeCircle(r, FreeCAD.Vector(-half_flat, 0.0, z), z_axis, 90.0, 270.0)
    return Part.Wire([e1, a1, e2, a2])


def _make_single_tweezer_pin(shaft_d: float, p: Params = PARAMS) -> Part.Shape:
    """Build a single tweezer-grab shear pin cap-down at Z=[0..head_h + pin_shaft_len]."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    r_shaft = shaft_d / 2.0
    r_tip = r_shaft - p.pin_tip_d_reduction / 2.0
    cyl_h = p.pin_shaft_len - p.pin_tip_cone_h

    head = _make_stadium_prism(p.head_w, p.head_th, p.head_h)

    # Keep collar strictly within the +/-1.50 mm flat grip faces with zero untrimmed B-Rep bounds
    half_th = p.head_th / 2.0
    r_collar = r_shaft + p.pin_collar_h
    if r_collar <= half_th + 1e-6:
        collar = Part.makeCone(
            r_collar, r_shaft, p.pin_collar_h, FreeCAD.Vector(0.0, 0.0, p.head_h), z_axis
        )
    elif r_shaft < half_th - 1e-4:
        w_bot = _make_stadium_wire(2.0 * r_collar, p.head_th, p.head_h)
        w_top = Part.Wire([Part.makeCircle(r_shaft, FreeCAD.Vector(0.0, 0.0, p.head_h + p.pin_collar_h))])
        collar = Part.makeLoft([w_bot, w_top], True, True)
    else:
        r_inner = max(half_th - p.pin_collar_h, 0.10)
        dx = r_collar - half_th
        c_left = Part.makeCone(
            half_th, r_inner, p.pin_collar_h, FreeCAD.Vector(-dx, 0.0, p.head_h), z_axis
        )
        c_right = Part.makeCone(
            half_th, r_inner, p.pin_collar_h, FreeCAD.Vector(dx, 0.0, p.head_h), z_axis
        )
        collar = c_left.fuse(c_right)

    shaft = Part.makeCylinder(r_shaft, cyl_h, FreeCAD.Vector(0.0, 0.0, p.head_h), z_axis)
    tip = Part.makeCone(
        r_shaft, r_tip, p.pin_tip_cone_h, FreeCAD.Vector(0.0, 0.0, p.head_h + cyl_h), z_axis
    )
    return head.fuse(collar).fuse(shaft).fuse(tip)


def build_coupon_tweezer_pins_11x(p: Params = PARAMS) -> tuple[Part.Shape, dict[str, Part.Shape]]:
    """Build 11x cap-down tweezer-grab pins (Dia 2.00..3.00) on a labeled snip-off carrier rail."""
    n_pins = len(p.pin_shaft_ds)
    margin_x = 6.00
    rail_len = 2.0 * margin_x + (n_pins - 1) * p.pin_pitch_x
    rail = make_box(0.0, rail_len, 0.0, p.rail_d, 0.0, p.rail_h)

    pin_singles: dict[str, Part.Shape] = {}
    pin_parts: list[Part.Shape] = []
    pin_y = 11.00

    for idx, shaft_d in enumerate(p.pin_shaft_ds):
        px = margin_x + idx * p.pin_pitch_x
        lbl_str = f"{shaft_d:.1f}"
        lbl = _make_text_solid(lbl_str, size=4.50, depth=p.label_depth + 0.20)
        lbl.translate(FreeCAD.Vector(px, p.rail_d / 2.0, p.rail_h - p.label_depth))
        rail = rail.cut(lbl)

        tab = make_box(
            px - p.tab_w / 2.0,
            px + p.tab_w / 2.0,
            p.rail_d - 0.20,
            pin_y - p.head_th / 2.0 + 0.20,
            0.0,
            p.tab_h,
        )
        pin_local = _make_single_tweezer_pin(shaft_d, p)
        pin_singles[lbl_str] = pin_local
        pin_placed = pin_local.copy()
        pin_placed.translate(FreeCAD.Vector(px, pin_y, 0.0))
        pin_parts.append(tab.fuse(pin_placed))

    combined = rail
    for pp in pin_parts:
        combined = combined.fuse(pp)
    return combined, pin_singles


def main() -> int:
    out_dir = Path(__file__).resolve().parent
    out_dir.mkdir(parents=True, exist_ok=True)
    stl_dir = out_dir / "stl"
    step_dir = out_dir / "step"
    stl_dir.mkdir(parents=True, exist_ok=True)
    step_dir.mkdir(parents=True, exist_ok=True)

    doc = FreeCAD.newDocument("Enclosure_Test_Prints")

    # 1. Existing Test Prints (v3 extended 11-pin & 11-step dovetail ranges)
    pin_socket_coupon = build_pin_socket_test_coupon(
        bore_radii=EXTENDED_BORE_RADII,
        pin_radii=EXTENDED_PIN_RADII,
        sock_depth=SOCK_DEPTH,
        pin_total_h=PI5_PCB_TH + PIN_ENGAGE,
    )
    example_stack = build_example_test_stack_plate()
    combined_coupon, dt_wing_verify, dt_male_stubs = build_combined_fit_test_coupon()

    # 2. NEW Support-Free 3-Design Feet Test Kit
    feet_block = build_feet_pocket_test_block()
    tpu_feet_plate, tpu_singles = build_tpu_feet_test_plate()
    rigid_feet_plate, rigid_singles = build_rigid_feet_test_plate()

    # 3. VESA 100x100 M4 Screw Fitting Test Kit
    vesa_gauge = build_vesa_m4_slot_width_gauge()
    vesa_dual_jig = build_vesa_100mm_dual_ear_fit_jig()

    # 4. NEW Flush Dovetail Locking-Pin Calibration Set
    flush_socket_set = build_coupon_dovetail_socket_set(PARAMS)
    flush_key_set, flush_key_locals = build_coupon_dovetail_key_set(PARAMS)
    flush_pins_11x, flush_pin_singles = build_coupon_tweezer_pins_11x(PARAMS)

    printable_parts = [
        ("Pin_Socket_Fit_Test_Coupon", pin_socket_coupon),
        ("Example_Test_Set_Single_Stack", example_stack),
        ("Combined_Enclosure_Fit_Test_Coupon", combined_coupon),
        ("Feet_Pocket_Test_Block", feet_block),
        ("Feet_Test_TPU_95A", tpu_feet_plate),
        ("Feet_Test_Rigid_PLA_PETG_ABS", rigid_feet_plate),
        ("VESA_M4_Slot_Width_Gauge", vesa_gauge),
        ("VESA_100mm_Dual_Ear_Fit_Jig", vesa_dual_jig),
        ("Coupon_Dovetail_Socket_Set", flush_socket_set),
        ("Coupon_Dovetail_Key_Set", flush_key_set),
        ("Coupon_Tweezer_Pins_11x", flush_pins_11x),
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

    doc.addObject("Part::Feature", "Dovetail_Wing_Verify").Shape = dt_wing_verify
    for name, stub_local in dt_male_stubs:
        docked = stub_local.copy()
        docked.translate(FreeCAD.Vector(DT_WING_W / 2.0, -DT_DX, 2.80))
        doc.addObject("Part::Feature", name).Shape = docked

    flush_wing_xs = [
        PARAMS.wing_margin_x + PARAMS.wing_w / 2.0 + i * PARAMS.wing_pitch_x
        for i in range(len(PARAMS.socket_bore_ds))
    ]
    flush_pin_labels = ("2.3", "2.5", "2.7")
    for idx, (xc, pin_lbl) in enumerate(zip(flush_wing_xs, flush_pin_labels)):
        key_docked = flush_key_locals[idx].copy()
        key_docked.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 90.0)
        key_docked.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 180.0)
        key_docked.translate(FreeCAD.Vector(xc, PARAMS.key_tol_y, PARAMS.wing_stop_h + 0.02))
        doc.addObject("Part::Feature", f"Flush_Key_{idx}_Docked").Shape = key_docked

        pin_docked = flush_pin_singles[pin_lbl].copy()
        pin_docked.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 90.0)
        pin_docked.translate(FreeCAD.Vector(xc, PARAMS.wing_dx + 0.02, PARAMS.socket_z))
        doc.addObject("Part::Feature", f"Flush_Pin_{idx}_Docked").Shape = pin_docked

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
    pairs.extend([[name, "Dovetail_Wing_Verify"] for name, _ in dt_male_stubs])
    for idx in range(len(PARAMS.socket_bore_ds)):
        pairs.extend([
            [f"Flush_Key_{idx}_Docked", "Coupon_Dovetail_Socket_Set"],
            [f"Flush_Pin_{idx}_Docked", "Coupon_Dovetail_Socket_Set"],
            [f"Flush_Pin_{idx}_Docked", f"Flush_Key_{idx}_Docked"],
        ])
    (out_dir / "verify_pairs.json").write_text(json.dumps(pairs, indent=2), encoding="utf-8")

    clearance_checks = [[name, "Feet_Pocket_Test_Block", 0.02] for name, _ in docked_feet]
    clearance_checks.extend([
        ["VESA_Gauge_M4_Screw_Docked", "VESA_M4_Slot_Width_Gauge", 0.14],
        ["VESA_Jig_M4_Top_Docked", "VESA_100mm_Dual_Ear_Fit_Jig", 0.14],
        ["VESA_Jig_M4_Bot_Docked", "VESA_100mm_Dual_Ear_Fit_Jig", 0.14],
    ])
    dt_min_clearances = (0.25, 0.21, 0.18, 0.15, 0.12, 0.095, 0.05, 0.008)
    for (name, _), min_clr in zip(dt_male_stubs, dt_min_clearances):
        clearance_checks.append([name, "Dovetail_Wing_Verify", min_clr])
    for idx in range(len(PARAMS.socket_bore_ds)):
        clearance_checks.extend([
            [f"Flush_Key_{idx}_Docked", "Coupon_Dovetail_Socket_Set", 0.02],
            [f"Flush_Pin_{idx}_Docked", "Coupon_Dovetail_Socket_Set", 0.24],
            [f"Flush_Pin_{idx}_Docked", f"Flush_Key_{idx}_Docked", 0.015],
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

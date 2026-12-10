#!/usr/bin/env python3
"""Parametric FreeCAD generator for the Tolerance-Resilient Retention Mechanism Benchmark Suite (Rev 2).

Rev 2 (2026-12-10 — Print #1 Caliper & CAD Geometry Fixes):
- Canonical wings strictly via `enclosure_primitives.make_dovetail_wing` (12.00 <-> 8.00 mm),
  0.40 mm x 45-deg top lead-in bevels, and front-face embossed `D1` / `D2` / `D3` labels.
- Slope-matched keys (11.40 <-> 7.64 mm, 4.70 mm thick, exact 0.4000 slope) with continuous
  0.35 mm x 45-deg chamfers along both full-length bed-contact edges (`Z = 0.00 mm`).
- D1 Redesigned Quarter-Turn Bayonet Cam: 2.50 x 4.30 mm (R = 0.50) rounded-rect keyhole
  with 45-deg wall peak, Dia 5.70 mm key counterbore, and 1.60 mm flat-printed CamPins
  (5.00 mm head with 0.35 mm positive stop/end, 1.50 x 1.60 shaft, 3.80 mm T-lug).
- D2 Refined Compliant Spring Latch: flush top (no T-handle), 1.20 mm flexure beam,
  45-deg gusseted back ramp feeding the 1.10 mm detent nib.
- D3 Refined 4.5-deg Conical Taper Pin: Dia 3.45 mm key bore, -0.15 mm compensated
  Dia 2.90 -> 2.25 mm taper pin sweep (-0.10 / 0.00 / +0.10 mm).
- Plate 2 Preventive Rev 2 Calibration (+0.15 mm bore shift while keeping <= Dia 2.40/2.45 mm
  M2.5 pass-through pin ceiling and 0.00 mm step):
  - PCB_M25_Hole_Gauge: Dia 2.85 / 2.95 / 3.05 mm (+ real Dia 2.75 mm FR-4 PCB assertion).
  - S1 ribs: Dia 2.30 / 2.40 / 2.50 mm inscribed (1.20 mm root -> 0.60 mm rounded crest).
  - S2 collet throats: Dia 2.35 / 2.45 / 2.55 mm with 45-deg transitions on both sides.
  - S3 taper socket: Dia 2.60 -> 2.00 mm with Dia 2.25 / 2.35 / 2.45 mm plugs.
"""

from __future__ import annotations

import json
import math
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
    export_assembly_step,
    export_printable_part,
    make_dovetail_wing,
)


@dataclass(frozen=True)
class MechParams:
    """Single source of truth for Plate 1 (D1-D3) and Plate 2 (S1-S3 + Gauge) Rev 2 (mm)."""

    # Canonical shell & dovetail envelope
    wall_th: float = 2.40
    floor_th: float = 2.40
    roof_th: float = 2.40
    block_w_x: float = 26.00
    grip_depth_y: float = 18.00
    base_h: float = 15.00
    lid_h: float = 15.00
    total_h: float = 30.00
    base_lock_z: float = 8.70
    lid_lock_z: float = 22.50
    wing_w: float = 22.00
    wing_dx: float = 5.00
    wing_w_in: float = 8.00
    wing_w_out: float = 12.00
    wing_mouth_bevel: float = 0.40
    key_w_outer: float = 11.40   # Rev 2 slope-matched 0.4000 flank
    key_w_inner: float = 7.64    # Rev 2: (11.40 - 7.64) / (2 * 4.70) = 0.4000
    key_tol_y: float = 0.30      # 4.70 mm thick key
    key_chamfer: float = 0.80
    key_bed_chamfer: float = 0.35
    key_seat_z: float = 2.42     # +0.02 mm above 2.40 mm bottom stop shelf

    # D1 — Quarter-Turn Bayonet Cam Lock (Rev 2)
    d1_boss_th: float = 4.60     # 2.40 mm wall + 2.20 mm 45-deg corbeled boss
    d1_bridge_th: float = 1.80
    d1_cam_ramp: float = 0.35    # 1.80 -> 2.15 mm progressive bridge thickness
    d1_cavity_d: float = 5.40
    d1_cavity_depth: float = 2.00
    d1_backing_th: float = 0.80
    d1_slot_w: float = 2.50
    d1_slot_l: float = 4.30
    d1_slot_corner_r: float = 0.50
    d1_key_pocket_d: float = 5.70
    d1_key_pocket_depth: float = 1.60
    d1_pin_th: float = 1.60
    d1_pin_bed_chamfer: float = 0.25
    d1_pin_head_w: float = 5.00
    d1_pin_head_tip_ch: float = 0.35
    d1_pin_head_d: float = 1.50
    d1_pin_shaft_w: float = 1.50
    d1_pin_shaft_ch: float = 0.25
    d1_pin_lug_w: float = 3.80
    d1_pin_lug_tip_ch: float = 0.25
    d1_pin_lug_d: float = 1.60
    d1_neck_sweep: tuple[float, ...] = (5.10, 5.35, 5.60)

    # D2 — Integrated Compliant Spring Latch on Key (Rev 2)
    d2_pocket_w: float = 4.00
    d2_pocket_h: float = 3.50
    d2_pocket_d: float = 1.20
    d2_slot_kerf: float = 1.00
    d2_beam_w: float = 3.20
    d2_beam_len: float = 14.00
    d2_beam_th: float = 1.20     # Thinned from 1.60 mm for safe PLA elastic strain
    d2_nib_proj: float = 1.10    # 0.80 mm active wall engagement past 0.30 mm tol_y
    d2_entry_deg: float = 30.0
    d2a_exit_deg: float = 45.0
    d2b_exit_deg: float = 80.0

    # D3 — Self-Locking 4.5-deg Conical Taper Pin (Rev 2)
    d3_taper_deg: float = 4.5
    d3_bore_mouth_d: float = 3.10
    d3_bore_tip_d: float = 2.40
    d3_bore_depth: float = 4.45
    d3_backing_th: float = 1.00
    d3_key_pocket_w: float = 4.80
    d3_key_pocket_l: float = 8.00
    d3_key_pocket_d: float = 2.00
    d3_key_bore_d: float = 3.45  # Opened from 3.30 mm
    d3_pin_head_w: float = 4.40
    d3_pin_head_th: float = 3.00
    d3_pin_head_h: float = 1.60
    d3_pin_upper_len: float = 2.70
    d3_pin_upper_d: float = 2.90 # Pre-compensated -0.15 mm
    d3_pin_taper_len: float = 3.80
    d3_pin_taper_end_d: float = 2.25
    d3_pin_tip_len: float = 0.80
    d3_pin_offsets: tuple[float, ...] = (-0.10, 0.00, 0.10)

    # Plate 2 — Shared Standoff / Plug Envelope & M2.5 Rule
    pcb_gauge_holes: tuple[float, ...] = (2.85, 2.95, 3.05)  # Rev 2 vertical-bore compensation
    pcb_real_m25_d: float = 2.75
    ped_r: float = 3.20          # Dia 6.40 mm Base pedestal
    ped_collar_r: float = 4.00
    ped_collar_h: float = 0.80
    ped_h: float = 6.00          # Above 2.40 mm Base floor -> Z = 8.40 mm
    standoff_h: float = 15.00
    standoff_r: float = 3.00     # Dia 6.00 mm stacking standoff
    sock_depth: float = 6.00
    plug_cap_r: float = 2.80     # Dia 5.60 x 2.00 mm cap
    plug_cap_h: float = 2.00
    pin_len_below_shoulder: float = 5.80
    pcb_pass_zone_h: float = 1.60
    pin_tip_cone_h: float = 1.20

    # S1 — Trilobular 3-Rib Bore + Gentle Taper Pin (Rev 2)
    s1_main_bore_d: float = 3.20
    s1_funnel_d: float = 4.00
    s1_funnel_h: float = 1.00
    s1_rib_root_w: float = 1.20
    s1_rib_crest_w: float = 0.60
    s1_rib_inscribed_ds: tuple[float, ...] = (2.30, 2.40, 2.50)
    s1_pin_top_d: float = 2.40
    s1_pin_bot_d: float = 2.10
    s1_pin_tip_d: float = 1.30

    # S2 — Slotted 3-Jaw Compliant Collet + Beaded Pin (Rev 2)
    s2_funnel_d: float = 3.80
    s2_funnel_h: float = 1.00
    s2_throat_ds: tuple[float, ...] = (2.35, 2.45, 2.55)
    s2_cavity_d: float = 2.65
    s2_slot_w: float = 0.70
    s2_slot_depth: float = 4.50
    s2_relief_hole_d: float = 0.90
    s2_pin_core_d: float = 2.20
    s2_pin_bead_d: float = 2.45
    s2_pin_bead_center_d: float = 4.10
    s2_pin_tip_d: float = 1.30

    # S3 — Two-Stage Stepped Loose Standoff + 4.0-deg Taper Plug (Rev 2)
    s3_base_bore_d: float = 3.00
    s3_base_funnel_d: float = 4.00
    s3_base_funnel_h: float = 1.00
    s3_pin_top_d: float = 2.40
    s3_pin_loose_d: float = 2.00
    s3_pin_tip_d: float = 1.20
    s3_taper_sock_mouth_d: float = 2.60
    s3_taper_sock_bot_d: float = 2.00
    s3_taper_len: float = 4.30
    s3_taper_funnel_d: float = 3.75
    s3_taper_funnel_h: float = 0.80
    s3_plug_top_ds: tuple[float, ...] = (2.25, 2.35, 2.45)

    label_depth: float = 0.45

    @property
    def key_depth(self) -> float:
        return self.wing_dx - self.key_tol_y

    @property
    def base_key_y(self) -> float:
        return self.base_lock_z - self.key_seat_z

    @property
    def lid_key_y(self) -> float:
        return self.lid_lock_z - self.key_seat_z


P = MechParams()


# ---------------------------------------------------------------------------
# Shared Geometry, Text, and Slot Helpers
# ---------------------------------------------------------------------------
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


def _make_text(text: str, size: float, depth: float) -> Part.Shape:
    wire_groups = Part.makeWireString(text, _find_label_font(), size, 0.0)
    solids = []
    for wires in wire_groups:
        if not wires:
            continue
        face = Part.makeFace(wires, "Part::FaceMakerBullseye")
        solids.append(face.extrude(FreeCAD.Vector(0.0, 0.0, depth)))
    if not solids:
        raise ValueError(f"Empty text solid for {text!r}")
    comp = Part.Compound(solids)
    bb = comp.BoundBox
    comp.translate(FreeCAD.Vector(-(bb.XMin + bb.XMax) / 2.0, -(bb.YMin + bb.YMax) / 2.0, -bb.ZMin))
    return comp


def _make_dots_row(count: int, r: float = 0.48, depth: float = 0.55, pitch: float = 1.35) -> Part.Shape:
    z_axis = FreeCAD.Vector(0, 0, 1)
    dots = []
    for i in range(count):
        dx = (i - (count - 1) * 0.5) * pitch
        dots.append(Part.makeCylinder(r, depth, FreeCAD.Vector(dx, 0.0, 0.0), z_axis))
    return Part.Compound(dots)


def _stadium_z(length_x: float, width_y: float, height_z: float, z0: float = 0.0) -> Part.Shape:
    z_axis = FreeCAD.Vector(0, 0, 1)
    if length_x >= width_y:
        r = width_y / 2.0
        half = (length_x - width_y) / 2.0
        parts = [
            Part.makeCylinder(r, height_z, FreeCAD.Vector(-half, 0.0, z0), z_axis),
            Part.makeCylinder(r, height_z, FreeCAD.Vector(half, 0.0, z0), z_axis),
        ]
        if half > 1e-4:
            parts.append(_box(-half, half, -r, r, z0, z0 + height_z))
    else:
        r = length_x / 2.0
        half = (width_y - length_x) / 2.0
        parts = [
            Part.makeCylinder(r, height_z, FreeCAD.Vector(0.0, -half, z0), z_axis),
            Part.makeCylinder(r, height_z, FreeCAD.Vector(0.0, half, z0), z_axis),
        ]
        if half > 1e-4:
            parts.append(_box(-r, r, -half, half, z0, z0 + height_z))
    shp = parts[0]
    for pt in parts[1:]:
        shp = shp.fuse(pt)
    return shp


def _rounded_rect_z(w_x: float, l_y: float, corner_r: float, height_z: float, z0: float = 0.0) -> Part.Shape:
    """Build a rounded-corner rectangular prism [w_x x l_y x height_z] centered at X=0, Y=0."""
    hx = w_x / 2.0
    hy = l_y / 2.0
    cx = hx - corner_r
    cy = hy - corner_r
    z_axis = FreeCAD.Vector(0, 0, 1)
    parts = [
        _box(-cx, cx, -hy, hy, z0, z0 + height_z),
        _box(-hx, hx, -cy, cy, z0, z0 + height_z),
    ]
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            parts.append(Part.makeCylinder(corner_r, height_z, FreeCAD.Vector(sx * cx, sy * cy, z0), z_axis))
    shp = parts[0]
    for pt in parts[1:]:
        shp = shp.fuse(pt)
    return shp


def _teardrop_cyl_y(
    x: float,
    y_start: float,
    length: float,
    r: float,
    z_center: float,
    apex_sign: int,
) -> Part.Shape:
    """Horizontal Y cylinder with a tangent 45-deg teardrop crown along `apex_sign * Z`."""
    y_dir = FreeCAD.Vector(0.0, -1.0, 0.0)
    cyl = Part.makeCylinder(r, length, FreeCAD.Vector(x, y_start, z_center), y_dir)
    rt2 = math.sqrt(2.0)
    z_tan = z_center + apex_sign * (r / rt2)
    z_apex = z_center + apex_sign * (r * rt2)
    dx = r / rt2
    pts = [
        FreeCAD.Vector(x, y_start, z_center),
        FreeCAD.Vector(x - dx, y_start, z_tan),
        FreeCAD.Vector(x, y_start, z_apex),
        FreeCAD.Vector(x + dx, y_start, z_tan),
        FreeCAD.Vector(x, y_start, z_center),
    ]
    crown = Part.Face(Part.makePolygon(pts)).extrude(FreeCAD.Vector(0.0, -length, 0.0))
    return cyl.fuse(crown)


def _teardrop_cone_y(
    x: float,
    y_start: float,
    length: float,
    r0: float,
    r1: float,
    z_center: float,
    apex_sign: int,
    mouth_ext: float = 0.20,
) -> Part.Shape:
    """Horizontal -Y tapered cone with tangent 45-deg teardrop crown preserving `Part.Cone` faces."""
    y_dir = FreeCAD.Vector(0.0, -1.0, 0.0)
    cone = Part.makeCone(r0, r1, length, FreeCAD.Vector(x, y_start, z_center), y_dir)
    slope = (r0 - r1) / length
    r_ext = r0 + slope * mouth_ext
    mouth = Part.makeCylinder(r_ext, mouth_ext + 0.02, FreeCAD.Vector(x, y_start + mouth_ext, z_center), y_dir)

    rt2 = math.sqrt(2.0)

    def _crown_wire(y_val: float, rad: float) -> Part.Wire:
        dx = rad / rt2
        zt = z_center + apex_sign * dx
        za = z_center + apex_sign * (rad * rt2)
        pts = [
            FreeCAD.Vector(x, y_val, z_center),
            FreeCAD.Vector(x - dx, y_val, zt),
            FreeCAD.Vector(x, y_val, za),
            FreeCAD.Vector(x + dx, y_val, zt),
            FreeCAD.Vector(x, y_val, z_center),
        ]
        return Part.makePolygon(pts)

    crown_loft = Part.makeLoft(
        [_crown_wire(y_start + mouth_ext, r_ext), _crown_wire(y_start - length, r1)],
        True,
        True,
    )
    return cone.fuse(mouth).fuse(crown_loft)


# ---------------------------------------------------------------------------
# Plate 1 Helpers — Split Mini-Base / Mini-Lid Wing Blocks & Slope-Matched Keys
# ---------------------------------------------------------------------------
def _make_wing_mouth_bevel_cutter(z_entry: float, inward_sign: float, p: MechParams = P) -> Part.Shape:
    """Build pure-planar 0.40 mm x 45-deg top lead-in bevel cutters on both dovetail slot flanks."""
    slope = (p.wing_w_out - p.wing_w_in) / (2.0 * p.wing_dx)  # 0.4000
    over = 0.40
    y0 = -over
    dy = p.wing_dx + 2.0 * over
    b = p.wing_mouth_bevel
    z_root = z_entry + inward_sign * b
    z_over = z_entry - inward_sign * 0.20

    # Extrude each 45-deg bevel profile strictly parallel to its flank -> pure Plane B-Rep (zero BSplines)
    wedges = []
    for sx in (-1.0, 1.0):
        x_in = sx * ((p.wing_w_out / 2.0) + slope * over)
        xz_pts = [
            FreeCAD.Vector(x_in, y0, z_root),
            FreeCAD.Vector(x_in + sx * b, y0, z_entry),
            FreeCAD.Vector(x_in + sx * b, y0, z_over),
            FreeCAD.Vector(x_in - sx * 0.50, y0, z_over),
            FreeCAD.Vector(x_in - sx * 0.50, y0, z_root),
            FreeCAD.Vector(x_in, y0, z_root),
        ]
        # Shift inward along X as Y increases (`dx = -sx * slope * dy`)
        extrude_vec = FreeCAD.Vector(-sx * slope * dy, dy, 0.0)
        wedges.append(Part.Face(Part.makePolygon(xz_pts)).extrude(extrude_vec))
    return wedges[0].fuse(wedges[1])


def _make_front_wing_label(label: str, z_center: float, is_lid: bool) -> Part.Shape:
    """Emboss crisp 0.35 mm front label on left wing cheek (Y=4.90..5.35) without B-spline BBox gap."""
    wire_groups = Part.makeWireString(label, _find_label_font(), 3.40, 0.0)
    solids = []
    for wires in wire_groups:
        if not wires:
            continue
        poly_wires = []
        for w in wires:
            pts = w.discretize(Deflection=0.015)
            if (pts[0] - pts[-1]).Length > 1e-4:
                pts.append(pts[0])
            poly_wires.append(Part.makePolygon(pts))
        face = Part.makeFace(poly_wires, "Part::FaceMakerBullseye")
        solids.append(face.extrude(FreeCAD.Vector(0.0, 0.0, 0.45)))
    lbl = Part.Compound(solids)
    bb = lbl.BoundBox
    lbl.translate(FreeCAD.Vector(-(bb.XMin + bb.XMax) / 2.0, -(bb.YMin + bb.YMax) / 2.0, -bb.ZMin))
    lbl.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 90.0)
    lbl.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 180.0)
    lbl.translate(FreeCAD.Vector(-7.50, 4.90, z_center))
    del is_lid
    return lbl


def _make_split_wing_pair(label: str, p: MechParams = P) -> tuple[Part.Shape, Part.Shape]:
    """Build canonical 15+15 mm mini-Base + mini-Lid using enclosure_primitives.make_dovetail_wing."""
    hx = p.block_w_x / 2.0
    # Base (Z = 0.00 .. 15.00 mm)
    base_wall = _box(-hx, hx, -p.wall_th, 0.0, 0.0, p.base_h)
    base_floor = _box(-hx, hx, -p.grip_depth_y, -p.wall_th + 0.10, 0.0, p.floor_th)
    base_l = _box(-hx, -hx + p.wall_th, -p.grip_depth_y, -p.wall_th + 0.10, p.floor_th - 0.10, p.base_h)
    base_r = _box(hx - p.wall_th, hx, -p.grip_depth_y, -p.wall_th + 0.10, p.floor_th - 0.10, p.base_h)
    base_wing = make_dovetail_wing(
        0.0, 0.0, side=1, z_wing_min=0.0, z_slot_min=p.floor_th, z_top=p.base_h,
        w_wing_x=p.wing_w, dx_wing=p.wing_dx, w_inner=p.wing_w_in, w_outer=p.wing_w_out,
    )
    base = base_wall.fuse(base_floor).fuse(base_l).fuse(base_r).fuse(base_wing)
    base = base.cut(_make_wing_mouth_bevel_cutter(p.base_h, inward_sign=-1.0, p=p))

    lbl_b_floor = _make_text(label, size=4.60, depth=p.label_depth + 0.25)
    lbl_b_floor.translate(FreeCAD.Vector(0.0, -11.50, p.floor_th - p.label_depth))
    base = base.cut(lbl_b_floor).fuse(_make_front_wing_label(label, p.base_lock_z, is_lid=False))

    # Lid (assembled Z = 15.00 .. 30.00 mm)
    lid_wall = _box(-hx, hx, -p.wall_th, 0.0, p.base_h, p.total_h)
    lid_roof = _box(-hx, hx, -p.grip_depth_y, -p.wall_th + 0.10, p.total_h - p.roof_th, p.total_h)
    lid_l = _box(-hx, -hx + p.wall_th, -p.grip_depth_y, -p.wall_th + 0.10, p.base_h, p.total_h - p.roof_th + 0.10)
    lid_r = _box(hx - p.wall_th, hx, -p.grip_depth_y, -p.wall_th + 0.10, p.base_h, p.total_h - p.roof_th + 0.10)
    lid_wing = make_dovetail_wing(
        0.0, 0.0, side=1, z_wing_min=p.base_h, z_slot_min=p.base_h - 0.50, z_top=p.total_h,
        w_wing_x=p.wing_w, dx_wing=p.wing_dx, w_inner=p.wing_w_in, w_outer=p.wing_w_out,
    )
    lid = lid_wall.fuse(lid_roof).fuse(lid_l).fuse(lid_r).fuse(lid_wing)
    lid = lid.cut(_make_wing_mouth_bevel_cutter(p.total_h, inward_sign=-1.0, p=p))

    lbl_l_roof = _make_text(label, size=4.60, depth=p.label_depth + 0.25)
    lbl_l_roof.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    lbl_l_roof.translate(FreeCAD.Vector(0.0, -11.50, (p.total_h - p.roof_th) + p.label_depth))
    lid = lid.cut(lbl_l_roof).fuse(_make_front_wing_label(label, p.lid_lock_z, is_lid=True))
    return base, lid


def _orient_lid_for_print(lid_asm: Part.Shape, p: MechParams = P) -> Part.Shape:
    """Invert Lid 180 deg about X so roof Z=30 sits flush at ZMin=0.00 and YMin=0.00."""
    shp = lid_asm.copy()
    shp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    bb = shp.BoundBox
    shp.translate(FreeCAD.Vector(0.0, -bb.YMin, p.total_h))
    return shp


def _make_flat_key_blank(length: float, label: str, p: MechParams = P) -> Part.Shape:
    """Build Rev 2 slope-matched 11.40 <-> 7.64 mm key with 0.35 mm x 45-deg bed chamfers."""
    half_out = p.key_w_outer / 2.0  # 5.70 mm
    half_in = p.key_w_inner / 2.0   # 3.82 mm
    # 0.35 mm bed inset -> hits flank 5.70 - 0.40*z when z = 0.35 / 1.40 = 0.25 mm (exact 45 deg)
    slope = (half_out - half_in) / p.key_depth  # 0.4000
    dz_ch = p.key_bed_chamfer / (1.0 + slope)
    x_bot = half_out - p.key_bed_chamfer
    x_hit = half_out - slope * dz_ch
    pts = [
        FreeCAD.Vector(-x_bot, 0.0, 0.0),
        FreeCAD.Vector(x_bot, 0.0, 0.0),
        FreeCAD.Vector(x_hit, 0.0, dz_ch),
        FreeCAD.Vector(half_in, 0.0, p.key_depth),
        FreeCAD.Vector(-half_in, 0.0, p.key_depth),
        FreeCAD.Vector(-x_hit, 0.0, dz_ch),
        FreeCAD.Vector(-x_bot, 0.0, 0.0),
    ]
    key = Part.Face(Part.makePolygon(pts)).extrude(FreeCAD.Vector(0.0, length, 0.0))
    # 0.80 x 45-deg insertion lead-in bevel at Y=0.00 on upper flanks & back without eating Z=0
    lead_cut = Part.Face(Part.makePolygon([
        FreeCAD.Vector(-half_out - 0.5, -0.10, p.key_depth - p.key_chamfer),
        FreeCAD.Vector(-half_out - 0.5, -0.10, p.key_depth + 0.20),
        FreeCAD.Vector(-half_out - 0.5, p.key_chamfer + 0.10, p.key_depth + 0.20),
        FreeCAD.Vector(-half_out - 0.5, -0.10, p.key_depth - p.key_chamfer),
    ])).extrude(FreeCAD.Vector(2.0 * (half_out + 0.5), 0.0, 0.0))
    key = key.cut(lead_cut)

    # Also apply light 0.50 mm x 45-deg side lead-in bevels on Y=0.00 flanks
    for sx in (-1.0, 1.0):
        side_wedge = Part.Face(Part.makePolygon([
            FreeCAD.Vector(sx * (half_out - 0.60), -0.10, 0.0),
            FreeCAD.Vector(sx * (half_out + 0.50), -0.10, 0.0),
            FreeCAD.Vector(sx * (half_out + 0.50), 1.10, 0.0),
            FreeCAD.Vector(sx * (half_out - 0.60), -0.10, 0.0),
        ])).extrude(FreeCAD.Vector(0.0, 0.0, p.key_depth + 0.10))
        key = key.cut(side_wedge)

    lbl = _make_text(label, size=3.10, depth=p.label_depth + 0.20)
    lbl.translate(FreeCAD.Vector(0.0, length - 3.20, p.key_depth - p.label_depth))
    return key.cut(lbl)


def _dock_flat_key(key_flat: Part.Shape, seat_z: float | None = None, p: MechParams = P) -> Part.Shape:
    """Rotate a flat-printed key (`Z_print=0` is back face) into the Y+ wing assembly pose."""
    sz = p.key_seat_z if seat_z is None else seat_z
    shp = key_flat.copy()
    shp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 90.0)
    shp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 180.0)
    shp.translate(FreeCAD.Vector(0.0, p.key_tol_y, sz))
    return shp


# ---------------------------------------------------------------------------
# Station D1 — Redesigned Quarter-Turn Bayonet Cam Lock (Rev 2)
# ---------------------------------------------------------------------------
def _make_d1_cam_ramp_quadrants(z_lock: float, p: MechParams = P) -> Part.Shape:
    """Build two 180-deg symmetric +0.35 mm cam ramps strictly outside the |X| <= 1.25 keyhole."""
    y_bridge = -p.d1_bridge_th
    x_slot_clear = p.d1_slot_w / 2.0 + 0.06  # 1.31 mm > 1.25 mm keyhole edge
    r_out = p.d1_cavity_d / 2.0 - 0.02

    stages = [
        (42.0, 0.02),
        (60.0, p.d1_cam_ramp * 0.45),
        (78.0, p.d1_cam_ramp),
        (108.0, p.d1_cam_ramp),
    ]
    ramps = []
    for sign in (1.0, -1.0):
        wires_a = []
        wires_b = []
        for deg, dy in stages:
            rad = math.radians(deg)
            sx = sign * math.sin(rad)
            sz = sign * math.cos(rad)
            r_in = min(r_out - 0.15, x_slot_clear / max(0.30, math.sin(rad)))
            p_in_0 = FreeCAD.Vector(sx * r_in, y_bridge + 0.12, z_lock + sz * r_in)
            p_out_0 = FreeCAD.Vector(sx * r_out, y_bridge + 0.12, z_lock + sz * r_out)
            p_out_1 = FreeCAD.Vector(sx * r_out, y_bridge - dy, z_lock + sz * r_out)
            p_in_1 = FreeCAD.Vector(sx * r_in, y_bridge - dy, z_lock + sz * r_in)
            w = Part.makePolygon([p_in_0, p_out_0, p_out_1, p_in_1, p_in_0])
            if deg <= 78.0:
                wires_a.append(w)
            if deg >= 78.0:
                wires_b.append(w)
        ramps.append(Part.makeLoft(wires_a, True, True).fuse(Part.makeLoft(wires_b, True, True)))
    return ramps[0].fuse(ramps[1])


def _make_d1_wall_keyhole_cutter(z_lock: float, apex_sign: int, p: MechParams = P) -> Part.Shape:
    """2.50 x 4.30 mm (R=0.50) rounded-rect keyhole topped by a 45-deg roof peak along `apex_sign * Z`."""
    base_rect = _rounded_rect_z(
        p.d1_slot_w, p.d1_slot_l, p.d1_slot_corner_r, p.d1_bridge_th + 0.60, z0=0.0
    )
    base_rect.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 90.0)
    base_rect.translate(FreeCAD.Vector(0.0, 0.30, z_lock))

    # Tangent 45-deg roof peak above top R=0.50 corner arcs (centers at X=+-0.75, Z=z_lock+s*1.65)
    r = p.d1_slot_corner_r
    cx = p.d1_slot_w / 2.0 - r
    cy = p.d1_slot_l / 2.0 - r
    rt2 = math.sqrt(2.0)
    x_tan = cx + r / rt2
    z_tan = z_lock + apex_sign * (cy + r / rt2)
    z_apex = z_lock + apex_sign * (cy + r / rt2 + x_tan)
    pts = [
        FreeCAD.Vector(-cx, 0.30, z_lock + apex_sign * cy),
        FreeCAD.Vector(-x_tan, 0.30, z_tan),
        FreeCAD.Vector(0.0, 0.30, z_apex),
        FreeCAD.Vector(x_tan, 0.30, z_tan),
        FreeCAD.Vector(cx, 0.30, z_lock + apex_sign * cy),
        FreeCAD.Vector(-cx, 0.30, z_lock + apex_sign * cy),
    ]
    peak = Part.Face(Part.makePolygon(pts)).extrude(FreeCAD.Vector(0.0, -(p.d1_bridge_th + 0.60), 0.0))
    return base_rect.fuse(peak)


def _make_d1_boss_and_cavity(
    shell: Part.Shape,
    z_lock: float,
    is_lid: bool,
    p: MechParams = P,
) -> Part.Shape:
    pad_in = p.d1_boss_th - p.wall_th
    boss_w = 11.00
    y_in = -p.wall_th
    y_boss = -p.d1_boss_th

    if not is_lid:
        z_bot_corbel = p.floor_th + 0.20
        z_bot_flat = z_bot_corbel + pad_in
        z_top_flat = z_lock + 5.20
        yz = [
            FreeCAD.Vector(-boss_w / 2.0, y_in + 0.20, z_bot_corbel),
            FreeCAD.Vector(-boss_w / 2.0, y_boss, z_bot_flat),
            FreeCAD.Vector(-boss_w / 2.0, y_boss, z_top_flat),
            FreeCAD.Vector(-boss_w / 2.0, y_in + 0.20, z_top_flat),
        ]
        apex_sign = 1
    else:
        z_top_corbel = (p.total_h - p.roof_th) - 0.20
        z_top_flat = z_top_corbel - pad_in
        z_bot_flat = z_lock - 5.20
        yz = [
            FreeCAD.Vector(-boss_w / 2.0, y_in + 0.20, z_bot_flat),
            FreeCAD.Vector(-boss_w / 2.0, y_boss, z_bot_flat),
            FreeCAD.Vector(-boss_w / 2.0, y_boss, z_top_flat),
            FreeCAD.Vector(-boss_w / 2.0, y_in + 0.20, z_top_corbel),
        ]
        apex_sign = -1

    yz.append(yz[0])
    boss = Part.Face(Part.makePolygon(yz)).extrude(FreeCAD.Vector(boss_w, 0.0, 0.0))
    solid = shell.fuse(boss)

    # Cut Rev 2 2.50 x 4.30 mm (R=0.50) keyhole with 45-deg roof peak
    solid = solid.cut(_make_d1_wall_keyhole_cutter(z_lock, apex_sign, p))

    # Cut Dia 5.40 x 2.00 mm rear circular turn cavity with 45-deg teardrop crown
    cavity = _teardrop_cyl_y(
        0.0,
        y_start=-p.d1_bridge_th,
        length=p.d1_cavity_depth,
        r=p.d1_cavity_d / 2.0,
        z_center=z_lock,
        apex_sign=apex_sign,
    )
    solid = solid.cut(cavity)

    # Fuse progressive +0.35 mm cam ramps on rear bridge face
    solid = solid.fuse(_make_d1_cam_ramp_quadrants(z_lock, p))

    backing_probe = Part.makeCylinder(
        1.80, p.d1_backing_th - 0.05, FreeCAD.Vector(0.0, y_boss, z_lock), FreeCAD.Vector(0, 1, 0)
    )
    assert backing_probe.cut(solid).Volume <= 1e-4, "D1 rear backing compromised"
    return solid


def _make_chamfered_xy_block(
    hw: float,
    y0: float,
    y1: float,
    tip_ch: float,
    bed_ch: float,
    th: float,
) -> Part.Shape:
    """Build an XY-tip-chamfered rectangular block with a continuous `bed_ch x 45-deg` Z=0 bevel."""
    pts_top = [
        FreeCAD.Vector(-(hw - tip_ch), y0, bed_ch),
        FreeCAD.Vector(hw - tip_ch, y0, bed_ch),
        FreeCAD.Vector(hw, y0 + tip_ch, bed_ch),
        FreeCAD.Vector(hw, y1 - tip_ch, bed_ch),
        FreeCAD.Vector(hw - tip_ch, y1, bed_ch),
        FreeCAD.Vector(-(hw - tip_ch), y1, bed_ch),
        FreeCAD.Vector(-hw, y1 - tip_ch, bed_ch),
        FreeCAD.Vector(-hw, y0 + tip_ch, bed_ch),
    ]
    pts_top.append(pts_top[0])
    # Exact parallel inward offset by `bed_ch` along each edge normal at Z = 0.00 mm
    in_off = bed_ch * (math.sqrt(2.0) - 1.0)
    hw_i = hw - bed_ch
    y0_i = y0 + bed_ch
    y1_i = y1 - bed_ch
    ch_i = max(0.05, tip_ch - in_off)
    pts_bot = [
        FreeCAD.Vector(-(hw_i - ch_i), y0_i, 0.0),
        FreeCAD.Vector(hw_i - ch_i, y0_i, 0.0),
        FreeCAD.Vector(hw_i, y0_i + ch_i, 0.0),
        FreeCAD.Vector(hw_i, y1_i - ch_i, 0.0),
        FreeCAD.Vector(hw_i - ch_i, y1_i, 0.0),
        FreeCAD.Vector(-(hw_i - ch_i), y1_i, 0.0),
        FreeCAD.Vector(-hw_i, y1_i - ch_i, 0.0),
        FreeCAD.Vector(-hw_i, y0_i + ch_i, 0.0),
    ]
    pts_bot.append(pts_bot[0])
    bot_loft = Part.makeLoft([Part.makePolygon(pts_bot), Part.makePolygon(pts_top)], True, True)
    body = Part.Face(Part.makePolygon(pts_top)).extrude(FreeCAD.Vector(0.0, 0.0, th - bed_ch))
    return bot_loft.fuse(body)


def build_d1_station(p: MechParams = P) -> dict[str, Part.Shape]:
    base_raw, lid_raw = _make_split_wing_pair("D1", p)
    d1_base = _make_d1_boss_and_cavity(base_raw, p.base_lock_z, is_lid=False, p=p)
    d1_lid_asm = _make_d1_boss_and_cavity(lid_raw, p.lid_lock_z, is_lid=True, p=p)
    d1_lid_print = _orient_lid_for_print(d1_lid_asm, p)

    key = _make_flat_key_blank(p.total_h - p.key_seat_z, "D1", p)
    z_axis = FreeCAD.Vector(0, 0, 1)
    for y_st in (p.base_key_y, p.lid_key_y):
        pocket = Part.makeCylinder(
            p.d1_key_pocket_d / 2.0,
            p.d1_key_pocket_depth + 0.30,
            FreeCAD.Vector(0.0, y_st, p.key_depth - p.d1_key_pocket_depth),
            z_axis,
        )
        keyhole = _rounded_rect_z(
            p.d1_slot_w, p.d1_slot_l, p.d1_slot_corner_r, p.key_depth + 0.50, z0=-0.25
        )
        keyhole.translate(FreeCAD.Vector(0.0, y_st, 0.0))
        key = key.cut(pocket).cut(keyhole)

    pins: dict[str, Part.Shape] = {}
    for idx, neck_len in enumerate(p.d1_neck_sweep, start=1):
        # Print FLAT ON SIDE (Z_print = 0..1.60 mm) with continuous 0.25 mm bottom-edge chamfers
        head = _make_chamfered_xy_block(
            p.d1_pin_head_w / 2.0,
            0.0,
            p.d1_pin_head_d,
            p.d1_pin_head_tip_ch,
            p.d1_pin_bed_chamfer,
            p.d1_pin_th,
        )
        # 1.50 x 1.60 mm shaft with 0.25 mm chamfers along all 4 longitudinal edges
        sw = p.d1_pin_shaft_w / 2.0  # 0.75
        st = p.d1_pin_th             # 1.60
        sc = p.d1_pin_shaft_ch       # 0.25
        y_s0 = p.d1_pin_head_d - 0.15
        y_s1 = p.d1_pin_head_d + neck_len + 0.15
        xz_shaft = [
            FreeCAD.Vector(-(sw - sc), y_s0, 0.0),
            FreeCAD.Vector(sw - sc, y_s0, 0.0),
            FreeCAD.Vector(sw, y_s0, sc),
            FreeCAD.Vector(sw, y_s0, st - sc),
            FreeCAD.Vector(sw - sc, y_s0, st),
            FreeCAD.Vector(-(sw - sc), y_s0, st),
            FreeCAD.Vector(-sw, y_s0, st - sc),
            FreeCAD.Vector(-sw, y_s0, sc),
            FreeCAD.Vector(-(sw - sc), y_s0, 0.0),
        ]
        shaft = Part.Face(Part.makePolygon(xz_shaft)).extrude(FreeCAD.Vector(0.0, y_s1 - y_s0, 0.0))

        y_l0 = p.d1_pin_head_d + neck_len
        lug = _make_chamfered_xy_block(
            p.d1_pin_lug_w / 2.0,
            y_l0,
            y_l0 + p.d1_pin_lug_d,
            p.d1_pin_lug_tip_ch,
            p.d1_pin_bed_chamfer,
            p.d1_pin_th,
        )
        pin = head.fuse(shaft).fuse(lug)
        dots = _make_dots_row(idx, r=0.40, depth=p.label_depth + 0.15, pitch=1.15)
        dots.translate(FreeCAD.Vector(0.0, p.d1_pin_head_d / 2.0, p.d1_pin_th - p.label_depth + 0.10))
        pin = pin.cut(dots)
        pins[f"D1_CamPin_N{idx}"] = pin

    return {
        "D1_Wing_Base": d1_base,
        "D1_Wing_Lid": d1_lid_print,
        "D1_Wing_Lid_Asm": d1_lid_asm,
        "D1_Key": key,
        **pins,
    }


# ---------------------------------------------------------------------------
# Station D2 — Integrated Compliant Spring Latch on Key (Rev 2)
# ---------------------------------------------------------------------------
def _cut_d2_catch_pocket(
    shell: Part.Shape,
    z_lock: float,
    is_lid: bool,
    p: MechParams = P,
) -> Part.Shape:
    """Cut 4.00 x 3.50 x 1.20 mm rectangular catch pocket with 45-deg overhang roof chamfer."""
    hz = p.d2_pocket_h / 2.0
    hx = p.d2_pocket_w / 2.0
    ch = 0.40
    if not is_lid:
        yz = [
            FreeCAD.Vector(-hx, 0.20, z_lock - hz),
            FreeCAD.Vector(-hx, -p.d2_pocket_d, z_lock - hz),
            FreeCAD.Vector(-hx, -p.d2_pocket_d, z_lock + hz - ch),
            FreeCAD.Vector(-hx, -p.d2_pocket_d + ch, z_lock + hz),
            FreeCAD.Vector(-hx, 0.20, z_lock + hz),
        ]
    else:
        yz = [
            FreeCAD.Vector(-hx, 0.20, z_lock - hz),
            FreeCAD.Vector(-hx, -p.d2_pocket_d + ch, z_lock - hz),
            FreeCAD.Vector(-hx, -p.d2_pocket_d, z_lock - hz + ch),
            FreeCAD.Vector(-hx, -p.d2_pocket_d, z_lock + hz),
            FreeCAD.Vector(-hx, 0.20, z_lock + hz),
        ]
    yz.append(yz[0])
    pocket = Part.Face(Part.makePolygon(yz)).extrude(FreeCAD.Vector(p.d2_pocket_w, 0.0, 0.0))
    solid = shell.cut(pocket)

    backing_probe = _box(-1.50, 1.50, -p.wall_th, -p.d2_pocket_d - 0.05, z_lock - 1.20, z_lock + 1.20)
    assert backing_probe.cut(solid).Volume <= 1e-4, "D2 1.20 mm solid wall backing compromised"
    return solid


def _build_d2_key_variant(positive_lock: bool, p: MechParams = P) -> Part.Shape:
    """Build flush Rev 2 D2 key INVERTED FACE-DOWN on 7.64 mm face (`ZMin = 0.00`, nib +Z)."""
    half_in = p.key_w_inner / 2.0   # 3.82 mm at Z=0.00
    half_out = p.key_w_outer / 2.0  # 5.70 mm at Z=4.70
    slope = (half_out - half_in) / p.key_depth  # 0.4000
    # 0.35 mm bed inset -> hits outward-flaring flank x(z) = 3.82 + 0.40*z at z = 0.35 / 0.60 = 0.5833 mm
    dz_ch = p.key_bed_chamfer / (1.0 - slope)
    x_bot = half_in - p.key_bed_chamfer  # 3.47 mm
    x_hit = half_in + slope * dz_ch      # 4.0533 mm
    key_len = p.total_h - p.key_seat_z   # 27.58 mm (true flush top with Lid Z=30.00, no T-handle)

    pts = [
        FreeCAD.Vector(-x_bot, 0.0, 0.0),
        FreeCAD.Vector(x_bot, 0.0, 0.0),
        FreeCAD.Vector(x_hit, 0.0, dz_ch),
        FreeCAD.Vector(half_out, 0.0, p.key_depth),
        FreeCAD.Vector(-half_out, 0.0, p.key_depth),
        FreeCAD.Vector(-x_hit, 0.0, dz_ch),
        FreeCAD.Vector(-x_bot, 0.0, 0.0),
    ]
    key = Part.Face(Part.makePolygon(pts)).extrude(FreeCAD.Vector(0.0, key_len, 0.0))

    # Back-side & flank entry lead-in bevel at Y=0.00 (keeps Z=0.00 crisp)
    lead_cut = Part.Face(Part.makePolygon([
        FreeCAD.Vector(-half_out - 0.5, -0.10, p.key_depth - p.key_chamfer),
        FreeCAD.Vector(-half_out - 0.5, -0.10, p.key_depth + 0.20),
        FreeCAD.Vector(-half_out - 0.5, p.key_chamfer + 0.10, p.key_depth + 0.20),
        FreeCAD.Vector(-half_out - 0.5, -0.10, p.key_depth - p.key_chamfer),
    ])).extrude(FreeCAD.Vector(2.0 * (half_out + 0.5), 0.0, 0.0))
    key = key.cut(lead_cut)

    # Flexure pocket & kerf dimensions (thinned 1.20 mm cantilever beam)
    hb = p.d2_beam_w / 2.0            # 1.60 mm
    slot_x_out = hb + p.d2_slot_kerf  # 2.60 mm (leaves >= 0.87 mm / 1.22 mm sidewalls)
    y_tip = p.base_key_y - 1.50       # 4.78 mm
    y_anchor = y_tip + p.d2_beam_len  # 18.78 mm

    if not positive_lock:
        cavity = _box(-slot_x_out, slot_x_out, y_tip - p.d2_slot_kerf, y_anchor, p.d2_beam_th, p.key_depth + 0.30)
        slot_l = _box(-slot_x_out, -hb, y_tip - p.d2_slot_kerf, y_anchor, -0.20, p.d2_beam_th + 0.20)
        slot_r = _box(hb, slot_x_out, y_tip - p.d2_slot_kerf, y_anchor, -0.20, p.d2_beam_th + 0.20)
        slot_tip = _box(-slot_x_out, slot_x_out, y_tip - p.d2_slot_kerf, y_tip, -0.20, p.d2_beam_th + 0.20)
        key = key.cut(cavity).cut(slot_l).cut(slot_r).cut(slot_tip)
        lbl_str = "D2a"
        exit_deg = p.d2a_exit_deg
    else:
        y_pad_top = key_len - 1.38  # 26.20 mm (1.38 mm top solid bridge)
        cavity = _box(-slot_x_out, slot_x_out, y_tip - p.d2_slot_kerf, y_pad_top + 0.80, p.d2_beam_th, p.key_depth + 0.30)
        slot_l = _box(-slot_x_out, -hb, y_tip - p.d2_slot_kerf, y_pad_top + 0.80, -0.20, p.d2_beam_th + 0.20)
        slot_r = _box(hb, slot_x_out, y_tip - p.d2_slot_kerf, y_pad_top + 0.80, -0.20, p.d2_beam_th + 0.20)
        slot_tip = _box(-slot_x_out, slot_x_out, y_tip - p.d2_slot_kerf, y_tip, -0.20, p.d2_beam_th + 0.20)
        slot_top = _box(-slot_x_out, slot_x_out, y_pad_top, y_pad_top + 0.80, -0.20, p.d2_beam_th + 0.20)
        key = key.cut(cavity).cut(slot_l).cut(slot_r).cut(slot_tip).cut(slot_top)

        # Two thin 0.80 mm wide x 0.80 mm tall compliant torsion pivot bridges at y_anchor
        pivot_br = _box(-slot_x_out - 0.15, slot_x_out + 0.15, y_anchor - 0.40, y_anchor + 0.40, 0.0, 0.80)
        key = key.fuse(pivot_br)

        for gy in (y_anchor + 2.30, y_anchor + 4.00, y_anchor + 5.70):
            groove = _box(-hb + 0.20, hb - 0.20, gy - 0.30, gy + 0.30, -0.10, 0.40)
            key = key.cut(groove)
        lbl_str = "D2b"
        exit_deg = p.d2b_exit_deg

    # 45-deg gusseted back ramp transitioning from 1.20 mm beam up to Z=4.70 + 1.10 mm detent nib
    yc = p.base_key_y
    z_back = p.key_depth
    z_nib = z_back + p.d2_nib_proj
    flat_top_half = 0.22
    run_entry = p.d2_nib_proj / math.tan(math.radians(p.d2_entry_deg))
    run_exit = p.d2_nib_proj / math.tan(math.radians(exit_deg))
    y_nib_lo = max(y_tip + 0.10, yc - flat_top_half - run_entry)
    y_nib_hi = yc + flat_top_half + run_exit
    gusset_run = z_back - p.d2_beam_th  # 3.50 mm (45-deg gusset on trailing side toward anchor)
    y_gusset_foot = min(y_anchor - 1.20, y_nib_hi + gusset_run)

    nib_yz = [
        FreeCAD.Vector(-hb, y_nib_lo, p.d2_beam_th - 0.20),
        FreeCAD.Vector(-hb, y_gusset_foot, p.d2_beam_th - 0.20),
        FreeCAD.Vector(-hb, y_nib_hi, z_back),
        FreeCAD.Vector(-hb, yc + flat_top_half, z_nib),
        FreeCAD.Vector(-hb, yc - flat_top_half, z_nib),
        FreeCAD.Vector(-hb, y_nib_lo, z_back),
        FreeCAD.Vector(-hb, y_nib_lo, p.d2_beam_th - 0.20),
    ]
    nib = Part.Face(Part.makePolygon(nib_yz)).extrude(FreeCAD.Vector(p.d2_beam_w, 0.0, 0.0))
    key = key.fuse(nib)

    # Label cleanly on solid Y = 2.00 mm lower land below flexure kerf
    lbl = _make_text(lbl_str, size=2.30, depth=p.label_depth + 0.20)
    lbl.translate(FreeCAD.Vector(0.0, 2.05, p.key_depth - p.label_depth))
    return key.cut(lbl)


def _dock_d2_key(key_inv: Part.Shape, seat_z: float | None = None, p: MechParams = P) -> Part.Shape:
    """Dock face-down D2 key (`Z=0` is outer face, `Z=4.7` is back face) into Y+ wing assembly."""
    sz = p.key_seat_z if seat_z is None else seat_z
    shp = key_inv.copy()
    shp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 90.0)
    shp.translate(FreeCAD.Vector(0.0, p.wing_dx, sz))
    return shp


def build_d2_station(p: MechParams = P) -> dict[str, Part.Shape]:
    base_raw, lid_raw = _make_split_wing_pair("D2", p)
    d2_base = _cut_d2_catch_pocket(base_raw, p.base_lock_z, is_lid=False, p=p)
    d2_lid_asm = _cut_d2_catch_pocket(lid_raw, p.lid_lock_z, is_lid=True, p=p)
    d2_lid_print = _orient_lid_for_print(d2_lid_asm, p)

    key_a = _build_d2_key_variant(positive_lock=False, p=p)
    key_b = _build_d2_key_variant(positive_lock=True, p=p)
    return {
        "D2_Wing_Base": d2_base,
        "D2_Wing_Lid": d2_lid_print,
        "D2_Wing_Lid_Asm": d2_lid_asm,
        "D2a_Key_SoftDetent": key_a,
        "D2b_Key_PositiveLock": key_b,
    }


# ---------------------------------------------------------------------------
# Station D3 — Self-Locking 4.5-deg Conical Taper Pin (Rev 2)
# ---------------------------------------------------------------------------
def _make_d3_boss_and_taper_bore(
    shell: Part.Shape,
    z_lock: float,
    is_lid: bool,
    p: MechParams = P,
) -> Part.Shape:
    boss_total = p.d3_bore_depth + p.d3_backing_th  # 5.45 mm preserves >= 1.00 mm rear backing
    pad_in = boss_total - p.wall_th
    boss_w = 10.00
    y_in = -p.wall_th
    y_boss = -boss_total

    if not is_lid:
        z_bot_corbel = p.floor_th + 0.15
        z_bot_flat = z_bot_corbel + pad_in
        z_top_flat = z_lock + 3.80
        yz = [
            FreeCAD.Vector(-boss_w / 2.0, y_in + 0.20, z_bot_corbel),
            FreeCAD.Vector(-boss_w / 2.0, y_boss, z_bot_flat),
            FreeCAD.Vector(-boss_w / 2.0, y_boss, z_top_flat),
            FreeCAD.Vector(-boss_w / 2.0, y_in + 0.20, z_top_flat),
        ]
        apex_sign = 1
    else:
        z_top_corbel = (p.total_h - p.roof_th) - 0.15
        z_top_flat = z_top_corbel - pad_in
        z_bot_flat = z_lock - 3.80
        yz = [
            FreeCAD.Vector(-boss_w / 2.0, y_in + 0.20, z_bot_flat),
            FreeCAD.Vector(-boss_w / 2.0, y_boss, z_bot_flat),
            FreeCAD.Vector(-boss_w / 2.0, y_boss, z_top_flat),
            FreeCAD.Vector(-boss_w / 2.0, y_in + 0.20, z_top_corbel),
        ]
        apex_sign = -1

    yz.append(yz[0])
    boss = Part.Face(Part.makePolygon(yz)).extrude(FreeCAD.Vector(boss_w, 0.0, 0.0))
    solid = shell.fuse(boss)

    taper_cutter = _teardrop_cone_y(
        0.0,
        y_start=0.0,
        length=p.d3_bore_depth,
        r0=p.d3_bore_mouth_d / 2.0,
        r1=p.d3_bore_tip_d / 2.0,
        z_center=z_lock,
        apex_sign=apex_sign,
    )
    solid = solid.cut(taper_cutter)

    backing_probe = Part.makeCylinder(
        1.20, p.d3_backing_th - 0.04, FreeCAD.Vector(0.0, y_boss, z_lock), FreeCAD.Vector(0, 1, 0)
    )
    assert backing_probe.cut(solid).Volume <= 1e-4, "D3 1.00 mm rear backing compromised"
    return solid


def build_d3_station(p: MechParams = P) -> dict[str, Part.Shape]:
    base_raw, lid_raw = _make_split_wing_pair("D3", p)
    d3_base = _make_d3_boss_and_taper_bore(base_raw, p.base_lock_z, is_lid=False, p=p)
    d3_lid_asm = _make_d3_boss_and_taper_bore(lid_raw, p.lid_lock_z, is_lid=True, p=p)
    d3_lid_print = _orient_lid_for_print(d3_lid_asm, p)

    key = _make_flat_key_blank(p.total_h - p.key_seat_z, "D3", p)
    z_axis = FreeCAD.Vector(0, 0, 1)
    pocket_floor_z = p.key_depth - p.d3_key_pocket_d  # 2.70 mm
    bore_r = p.d3_key_bore_d / 2.0                    # 1.725 (Dia 3.45 mm)
    for y_st in (p.base_key_y, p.lid_key_y):
        pocket = _stadium_z(p.d3_key_pocket_w, p.d3_key_pocket_l, p.d3_key_pocket_d + 0.30, z0=pocket_floor_z)
        pocket.translate(FreeCAD.Vector(0.0, y_st, 0.0))
        through_bore = Part.makeCylinder(
            bore_r, pocket_floor_z + 0.40, FreeCAD.Vector(0.0, y_st, -0.20), z_axis
        )
        funnel = Part.makeCone(
            bore_r, bore_r + 0.40, 0.40, FreeCAD.Vector(0.0, y_st, pocket_floor_z - 0.40), z_axis
        )
        key = key.cut(pocket).cut(through_bore).cut(funnel)

    pins: dict[str, Part.Shape] = {}
    for idx, d_off in enumerate(p.d3_pin_offsets, start=1):
        r_up = (p.d3_pin_upper_d + d_off) / 2.0      # 2.80 / 2.90 / 3.00 -> R = 1.40 / 1.45 / 1.50
        r_tap_end = (p.d3_pin_taper_end_d + d_off) / 2.0  # 2.15 / 2.25 / 2.35
        r_tip = max(0.35, r_tap_end - p.d3_pin_tip_len * 0.50)

        head = _stadium_z(p.d3_pin_head_w, p.d3_pin_head_th, p.d3_pin_head_h, z0=0.0)
        z0 = p.d3_pin_head_h
        upper = Part.makeCylinder(r_up, p.d3_pin_upper_len, FreeCAD.Vector(0.0, 0.0, z0), z_axis)
        taper = Part.makeCone(
            r_up, r_tap_end, p.d3_pin_taper_len, FreeCAD.Vector(0.0, 0.0, z0 + p.d3_pin_upper_len), z_axis
        )
        tip = Part.makeCone(
            r_tap_end,
            r_tip,
            p.d3_pin_tip_len,
            FreeCAD.Vector(0.0, 0.0, z0 + p.d3_pin_upper_len + p.d3_pin_taper_len),
            z_axis,
        )
        pin = head.fuse(upper).fuse(taper).fuse(tip)
        dots = _make_dots_row(idx, r=0.45, depth=p.label_depth + 0.15, pitch=1.30)
        dots.translate(FreeCAD.Vector(0.0, 0.0, -0.05))
        pin = pin.cut(dots)
        pins[f"D3_TaperPin_M{idx}"] = pin

    return {
        "D3_Wing_Base": d3_base,
        "D3_Wing_Lid": d3_lid_print,
        "D3_Wing_Lid_Asm": d3_lid_asm,
        "D3_Key": key,
        **pins,
    }


# ---------------------------------------------------------------------------
# Plate 2 — PCB Gauge & Standoff / Locking Plug Mechanisms (S1, S2, S3 Rev 2)
# ---------------------------------------------------------------------------
def build_pcb_m25_gauge(p: MechParams = P) -> Part.Shape:
    """Build 40 x 16 x 1.50 mm flat M2.5 pass-through test gauge (Dia 2.85 / 2.95 / 3.05 mm)."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    bar = _box(0.0, 40.0, 0.0, 16.0, 0.0, 1.50)
    for idx, hd in enumerate(p.pcb_gauge_holes):
        cx = 8.0 + idx * 12.0
        hole = Part.makeCylinder(hd / 2.0, 2.0, FreeCAD.Vector(cx, 5.5, -0.25), z_axis)
        lbl = _make_text(f"{hd:.2f}", size=3.40, depth=p.label_depth + 0.15)
        lbl.translate(FreeCAD.Vector(cx, 12.0, 1.50 - p.label_depth))
        bar = bar.cut(hole).cut(lbl)
    return bar


def _make_base_bar(xs: list[float], bar_len: float, station_lbl: str, p: MechParams = P) -> Part.Shape:
    """Build compact labeled Base bar with Dia 6.40 mm solid pedestals at `xs` (`Z = 0..8.40 mm`)."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    bar = _box(0.0, bar_len, 0.0, 14.0, 0.0, p.floor_th)
    lbl = _make_text(station_lbl, size=3.40, depth=p.label_depth + 0.15)
    lbl.translate(FreeCAD.Vector(bar_len / 2.0, 1.9, p.floor_th - p.label_depth))
    bar = bar.cut(lbl)

    for idx, cx in enumerate(xs, start=1):
        ped = Part.makeCylinder(p.ped_r, p.ped_h + 0.10, FreeCAD.Vector(cx, 7.8, p.floor_th - 0.10), z_axis)
        collar = Part.makeCone(
            p.ped_collar_r, p.ped_r, p.ped_collar_h, FreeCAD.Vector(cx, 7.8, p.floor_th), z_axis
        )
        num_lbl = _make_text(str(idx), size=2.80, depth=p.label_depth + 0.15)
        num_lbl.translate(FreeCAD.Vector(cx, 1.9, p.floor_th - p.label_depth))
        bar = bar.fuse(ped).fuse(collar).cut(num_lbl)
    return bar


def _cut_rim_notches(shape: Part.Shape, count: int, outer_r: float = 3.00) -> Part.Shape:
    z_axis = FreeCAD.Vector(0, 0, 1)
    solid = shape
    for i in range(count):
        ang = (i - (count - 1) * 0.5) * 28.0
        n = _box(-0.35, 0.35, -outer_r - 0.30, -outer_r + 0.55, -0.05, 1.20)
        n.rotate(FreeCAD.Vector(0, 0, 0), z_axis, ang)
        solid = solid.cut(n)
    return solid


def _apply_s1_trilobular_socket(
    solid: Part.Shape,
    cx: float,
    cy: float,
    z_mouth: float,
    inscribed_d: float,
    opens_up: bool,
    p: MechParams = P,
) -> Part.Shape:
    """Cut Dia 3.20 mm bore + funnel and fuse 3 ribs (1.20 mm root -> 0.60 mm rounded crest)."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    sign_in = -1.0 if opens_up else 1.0
    r_main = p.s1_main_bore_d / 2.0
    r_fun = p.s1_funnel_d / 2.0
    r_inscr = inscribed_d / 2.0

    if opens_up:
        bore = Part.makeCylinder(r_main, p.sock_depth + 0.15, FreeCAD.Vector(cx, cy, z_mouth - p.sock_depth), z_axis)
        funnel = Part.makeCone(r_main, r_fun, p.s1_funnel_h, FreeCAD.Vector(cx, cy, z_mouth - p.s1_funnel_h), z_axis)
        mouth = Part.makeCylinder(r_fun, 0.25, FreeCAD.Vector(cx, cy, z_mouth), z_axis)
    else:
        bore = Part.makeCylinder(r_main, p.sock_depth + 0.15, FreeCAD.Vector(cx, cy, z_mouth - 0.15), z_axis)
        funnel = Part.makeCone(r_fun, r_main, p.s1_funnel_h, FreeCAD.Vector(cx, cy, z_mouth), z_axis)
        mouth = Part.makeCylinder(r_fun, 0.25, FreeCAD.Vector(cx, cy, z_mouth - 0.25), z_axis)
    out = solid.cut(bore.fuse(funnel).fuse(mouth))

    r_wall = r_main + 0.12
    hw_root = p.s1_rib_root_w / 2.0
    r_crest = p.s1_rib_crest_w / 2.0  # 0.30 mm rounded crest radius -> 0.60 mm crest
    y_crest_ctr = r_inscr + r_crest
    bevel_h = r_main - r_inscr
    rib_z_mouth = z_mouth + sign_in * 1.00
    rib_z_end = z_mouth + sign_in * (p.sock_depth - 0.05)

    for k in range(3):
        ang = 90.0 + k * 120.0
        sec_lo = min(rib_z_mouth, rib_z_end)
        sec_hi = max(rib_z_mouth, rib_z_end)
        h_rib = sec_hi - sec_lo
        poly = [
            FreeCAD.Vector(-hw_root, r_wall, sec_lo),
            FreeCAD.Vector(hw_root, r_wall, sec_lo),
            FreeCAD.Vector(r_crest, y_crest_ctr, sec_lo),
            FreeCAD.Vector(-r_crest, y_crest_ctr, sec_lo),
            FreeCAD.Vector(-hw_root, r_wall, sec_lo),
        ]
        web = Part.Face(Part.makePolygon(poly)).extrude(FreeCAD.Vector(0.0, 0.0, h_rib))
        crest_cyl = Part.makeCylinder(r_crest, h_rib, FreeCAD.Vector(0.0, y_crest_ctr, sec_lo), z_axis)
        rib = web.fuse(crest_cyl)

        if opens_up:
            cone_cut = Part.makeCone(
                r_inscr - 0.10, r_main + 0.05, bevel_h + 0.15,
                FreeCAD.Vector(0.0, 0.0, rib_z_mouth - bevel_h - 0.15), z_axis,
            )
        else:
            cone_cut = Part.makeCone(
                r_main + 0.05, r_inscr - 0.10, bevel_h + 0.15,
                FreeCAD.Vector(0.0, 0.0, rib_z_mouth), z_axis,
            )
        rib = rib.cut(cone_cut)
        rib.rotate(FreeCAD.Vector(0, 0, 0), z_axis, ang)
        rib.translate(FreeCAD.Vector(cx, cy, 0.0))
        out = out.fuse(rib)
    return out


def _make_s1_male_pin(z_shoulder: float, p: MechParams = P) -> Part.Shape:
    """Build 5.80 mm S1 pin (1.60 mm @ Dia 2.40 -> 3.00 mm taper -> 1.20 mm tip, 0.00 mm collar)."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    r_top = p.s1_pin_top_d / 2.0
    r_bot = p.s1_pin_bot_d / 2.0
    r_tip = p.s1_pin_tip_d / 2.0
    taper_h = p.pin_len_below_shoulder - p.pcb_pass_zone_h - p.pin_tip_cone_h

    pcb_cyl = Part.makeCylinder(r_top, p.pcb_pass_zone_h, FreeCAD.Vector(0, 0, z_shoulder), z_axis)
    taper = Part.makeCone(r_top, r_bot, taper_h, FreeCAD.Vector(0, 0, z_shoulder + p.pcb_pass_zone_h), z_axis)
    tip = Part.makeCone(
        r_bot, r_tip, p.pin_tip_cone_h, FreeCAD.Vector(0, 0, z_shoulder + p.pcb_pass_zone_h + taper_h), z_axis
    )
    return pcb_cyl.fuse(taper).fuse(tip)


def build_s1_station(p: MechParams = P) -> dict[str, Part.Shape]:
    xs = [8.0, 22.0, 36.0]
    base_bar = _make_base_bar(xs, 44.0, "S1", p)
    z_ped_top = p.floor_th + p.ped_h
    for cx, rib_d in zip(xs, p.s1_rib_inscribed_ds):
        base_bar = _apply_s1_trilobular_socket(base_bar, cx, 7.8, z_ped_top, rib_d, opens_up=True, p=p)

    standoffs: dict[str, Part.Shape] = {}
    z_axis = FreeCAD.Vector(0, 0, 1)
    for idx, rib_d in enumerate(p.s1_rib_inscribed_ds, start=1):
        body = Part.makeCylinder(p.standoff_r, p.standoff_h, FreeCAD.Vector(0, 0, 0), z_axis)
        body = _apply_s1_trilobular_socket(body, 0.0, 0.0, 0.0, rib_d, opens_up=False, p=p)
        body = _cut_rim_notches(body, idx, p.standoff_r)
        standoffs[f"S1_Standoff_{idx}"] = body.fuse(_make_s1_male_pin(p.standoff_h, p))

    plug_cap = Part.makeCylinder(p.plug_cap_r, p.plug_cap_h, FreeCAD.Vector(0, 0, 0), z_axis)
    lbl = _make_text("S1", size=2.30, depth=p.label_depth + 0.15)
    lbl.translate(FreeCAD.Vector(0.0, 0.0, -0.05))
    plug = plug_cap.cut(lbl).fuse(_make_s1_male_pin(p.plug_cap_h, p))
    return {"S1_Base_Bar": base_bar, **standoffs, "S1_Plug": plug}


# ---------------------------------------------------------------------------
# Station S2 — Slotted 3-Jaw Compliant Collet + Beaded Pin (Rev 2)
# ---------------------------------------------------------------------------
def _apply_s2_collet_socket(
    solid: Part.Shape,
    cx: float,
    cy: float,
    z_mouth: float,
    throat_d: float,
    outer_r: float,
    opens_up: bool,
    p: MechParams = P,
) -> Part.Shape:
    """Cut 6.00 mm S2 collet with exact 45-deg transitions on both sides of throat + Dia 0.90 holes."""
    z_axis = FreeCAD.Vector(0, 0, 1)
    r_fun = p.s2_funnel_d / 2.0
    r_mid = 1.40
    r_thr = throat_d / 2.0
    r_cav = p.s2_cavity_d / 2.0

    # Exact 45-deg transitions on BOTH sides of throat (zero internal overhangs in either print pose)
    d0 = 0.0
    d1 = p.s2_funnel_h                     # 1.00 mm (45-deg funnel 1.90 -> 1.40)
    d2 = d1 + max(0.08, r_mid - r_thr)     # 45-deg lead-in to throat
    d3 = d2 + 0.60                         # Throat land
    d4 = d3 + max(0.08, r_cav - r_thr)     # 45-deg expansion to Dia 2.65 cavity
    d5 = p.sock_depth                      # 6.00 mm

    def _d_to_z(d: float) -> float:
        return (z_mouth - d) if opens_up else (z_mouth + d)

    seg1 = Part.makeCone(
        r_mid if opens_up else r_fun, r_fun if opens_up else r_mid, d1 - d0,
        FreeCAD.Vector(cx, cy, min(_d_to_z(d0), _d_to_z(d1))), z_axis,
    )
    seg2 = Part.makeCone(
        r_thr if opens_up else r_mid, r_mid if opens_up else r_thr, d2 - d1,
        FreeCAD.Vector(cx, cy, min(_d_to_z(d1), _d_to_z(d2))), z_axis,
    )
    seg3 = Part.makeCylinder(r_thr, d3 - d2, FreeCAD.Vector(cx, cy, min(_d_to_z(d2), _d_to_z(d3))), z_axis)
    seg4 = Part.makeCone(
        r_cav if opens_up else r_thr, r_thr if opens_up else r_cav, d4 - d3,
        FreeCAD.Vector(cx, cy, min(_d_to_z(d3), _d_to_z(d4))), z_axis,
    )
    seg5 = Part.makeCylinder(r_cav, d5 - d4, FreeCAD.Vector(cx, cy, min(_d_to_z(d4), _d_to_z(d5))), z_axis)
    ext = Part.makeCylinder(
        r_fun, 0.25, FreeCAD.Vector(cx, cy, z_mouth if opens_up else z_mouth - 0.25), z_axis
    )
    out = solid.cut(seg1.fuse(seg2).fuse(seg3).fuse(seg4).fuse(seg5).fuse(ext))

    z_slot_lo = _d_to_z(p.s2_slot_depth) if opens_up else -0.20
    z_slot_hi = z_mouth + 0.20 if opens_up else p.s2_slot_depth
    z_hole = _d_to_z(p.s2_slot_depth)
    r_hole = p.s2_relief_hole_d / 2.0

    for k in range(3):
        ang = 90.0 + k * 120.0
        slot = _box(-p.s2_slot_w / 2.0, p.s2_slot_w / 2.0, 0.80, outer_r + 0.60, z_slot_lo, z_slot_hi)
        hole_cyl = Part.makeCylinder(
            r_hole, outer_r + 0.40, FreeCAD.Vector(0.0, 0.40, z_hole), FreeCAD.Vector(0, 1, 0)
        )
        rt2 = math.sqrt(2.0)
        crown_pts = [
            FreeCAD.Vector(0.0, 0.40, z_hole),
            FreeCAD.Vector(-r_hole / rt2, 0.40, z_hole + r_hole / rt2),
            FreeCAD.Vector(0.0, 0.40, z_hole + r_hole * rt2),
            FreeCAD.Vector(r_hole / rt2, 0.40, z_hole + r_hole / rt2),
            FreeCAD.Vector(0.0, 0.40, z_hole),
        ]
        crown = Part.Face(Part.makePolygon(crown_pts)).extrude(FreeCAD.Vector(0.0, outer_r + 0.40, 0.0))
        relief = slot.fuse(hole_cyl).fuse(crown)
        relief.rotate(FreeCAD.Vector(0, 0, 0), z_axis, ang)
        relief.translate(FreeCAD.Vector(cx, cy, 0.0))
        out = out.cut(relief)
    return out


def _make_s2_male_pin(z_shoulder: float, p: MechParams = P) -> Part.Shape:
    z_axis = FreeCAD.Vector(0, 0, 1)
    r_core = p.s2_pin_core_d / 2.0
    r_bead = p.s2_pin_bead_d / 2.0
    r_tip = p.s2_pin_tip_d / 2.0

    cyl_len = p.pin_len_below_shoulder - p.pin_tip_cone_h
    core = Part.makeCylinder(r_core, cyl_len, FreeCAD.Vector(0, 0, z_shoulder), z_axis)
    zc = z_shoulder + p.s2_pin_bead_center_d
    b_bot = Part.makeCone(r_core, r_bead, 0.40, FreeCAD.Vector(0, 0, zc - 0.45), z_axis)
    b_mid = Part.makeCylinder(r_bead, 0.10, FreeCAD.Vector(0, 0, zc - 0.05), z_axis)
    b_top = Part.makeCone(r_bead, r_core, 0.40, FreeCAD.Vector(0, 0, zc + 0.05), z_axis)
    tip = Part.makeCone(r_core, r_tip, p.pin_tip_cone_h, FreeCAD.Vector(0, 0, z_shoulder + cyl_len), z_axis)
    return core.fuse(b_bot).fuse(b_mid).fuse(b_top).fuse(tip)


def build_s2_station(p: MechParams = P) -> dict[str, Part.Shape]:
    xs = [8.0, 22.0, 36.0]
    base_bar = _make_base_bar(xs, 44.0, "S2", p)
    z_ped_top = p.floor_th + p.ped_h
    for cx, th_d in zip(xs, p.s2_throat_ds):
        base_bar = _apply_s2_collet_socket(base_bar, cx, 7.8, z_ped_top, th_d, p.ped_r, opens_up=True, p=p)

    standoffs: dict[str, Part.Shape] = {}
    z_axis = FreeCAD.Vector(0, 0, 1)
    for idx, th_d in enumerate(p.s2_throat_ds, start=1):
        body = Part.makeCylinder(p.standoff_r, p.standoff_h, FreeCAD.Vector(0, 0, 0), z_axis)
        body = _apply_s2_collet_socket(body, 0.0, 0.0, 0.0, th_d, p.standoff_r, opens_up=False, p=p)
        body = _cut_rim_notches(body, idx, p.standoff_r)
        standoffs[f"S2_Standoff_{idx}"] = body.fuse(_make_s2_male_pin(p.standoff_h, p))

    plug_cap = Part.makeCylinder(p.plug_cap_r, p.plug_cap_h, FreeCAD.Vector(0, 0, 0), z_axis)
    lbl = _make_text("S2", size=2.30, depth=p.label_depth + 0.15)
    lbl.translate(FreeCAD.Vector(0.0, 0.0, -0.05))
    plug = plug_cap.cut(lbl).fuse(_make_s2_male_pin(p.plug_cap_h, p))
    return {"S2_Base_Bar": base_bar, **standoffs, "S2_Plug": plug}


# ---------------------------------------------------------------------------
# Station S3 — Two-Stage Stepped Loose Standoff + 4.0-deg Taper Plug (Rev 2)
# ---------------------------------------------------------------------------
def build_s3_station(p: MechParams = P) -> dict[str, Part.Shape]:
    xs = [8.0, 22.0]
    base_bar = _make_base_bar(xs, 30.0, "S3", p)
    z_axis = FreeCAD.Vector(0, 0, 1)
    z_ped_top = p.floor_th + p.ped_h
    r_b = p.s3_base_bore_d / 2.0
    r_f = p.s3_base_funnel_d / 2.0
    for cx in xs:
        bore = Part.makeCylinder(r_b, p.sock_depth + 0.15, FreeCAD.Vector(cx, 7.8, z_ped_top - p.sock_depth), z_axis)
        funnel = Part.makeCone(r_b, r_f, p.s3_base_funnel_h, FreeCAD.Vector(cx, 7.8, z_ped_top - p.s3_base_funnel_h), z_axis)
        mouth = Part.makeCylinder(r_f, 0.25, FreeCAD.Vector(cx, 7.8, z_ped_top), z_axis)
        base_bar = base_bar.cut(bore.fuse(funnel).fuse(mouth))

    # S3_Standoff: 4.0-deg conical taper socket opened +0.15 mm (Dia 2.60 -> Dia 2.00 mm)
    so_body = Part.makeCylinder(p.standoff_r, p.standoff_h, FreeCAD.Vector(0, 0, 0), z_axis)
    r_m = p.s3_taper_sock_mouth_d / 2.0  # 1.30 (Dia 2.60)
    r_e = p.s3_taper_sock_bot_d / 2.0    # 1.00 (Dia 2.00)
    r_tf = p.s3_taper_funnel_d / 2.0     # 1.875 (Dia 3.75)
    so_taper = Part.makeCone(r_m, r_e, p.s3_taper_len, FreeCAD.Vector(0, 0, 0), z_axis)
    so_headroom = Part.makeCylinder(r_e, p.sock_depth - p.s3_taper_len + 0.10, FreeCAD.Vector(0, 0, p.s3_taper_len - 0.10), z_axis)
    so_funnel = Part.makeCone(r_tf, r_m, p.s3_taper_funnel_h, FreeCAD.Vector(0, 0, 0), z_axis)
    so_mouth = Part.makeCylinder(r_tf, 0.20, FreeCAD.Vector(0, 0, -0.20), z_axis)
    so_body = so_body.cut(so_taper.fuse(so_headroom).fuse(so_funnel).fuse(so_mouth))

    z0 = p.standoff_h
    r_ptop = p.s3_pin_top_d / 2.0
    r_ploose = p.s3_pin_loose_d / 2.0
    r_ptip = p.s3_pin_tip_d / 2.0
    step_h = r_ptop - r_ploose
    loose_cyl_h = (p.pin_len_below_shoulder - p.pcb_pass_zone_h - p.pin_tip_cone_h) - step_h
    p_top = Part.makeCylinder(r_ptop, p.pcb_pass_zone_h, FreeCAD.Vector(0, 0, z0), z_axis)
    p_step = Part.makeCone(r_ptop, r_ploose, step_h, FreeCAD.Vector(0, 0, z0 + p.pcb_pass_zone_h), z_axis)
    p_loose = Part.makeCylinder(r_ploose, loose_cyl_h, FreeCAD.Vector(0, 0, z0 + p.pcb_pass_zone_h + step_h), z_axis)
    p_tip = Part.makeCone(
        r_ploose, r_ptip, p.pin_tip_cone_h, FreeCAD.Vector(0, 0, z0 + p.pcb_pass_zone_h + step_h + loose_cyl_h), z_axis
    )
    standoff = so_body.fuse(p_top).fuse(p_step).fuse(p_loose).fuse(p_tip)

    # S3_Plug_1..3: 4.0-deg conical taper plugs swept at Dia 2.25 / 2.35 / 2.45 mm top OD
    plugs: dict[str, Part.Shape] = {}
    for idx, top_d in enumerate(p.s3_plug_top_ds, start=1):
        cap = Part.makeCylinder(p.plug_cap_r, p.plug_cap_h, FreeCAD.Vector(0, 0, 0), z_axis)
        r_p0 = top_d / 2.0
        r_p1 = (top_d - 0.60) / 2.0
        r_t2 = max(0.35, r_p1 - 0.325)
        shaft = Part.makeCone(r_p0, r_p1, p.s3_taper_len, FreeCAD.Vector(0, 0, p.plug_cap_h), z_axis)
        tip = Part.makeCone(
            r_p1, r_t2, p.pin_tip_cone_h, FreeCAD.Vector(0, 0, p.plug_cap_h + p.s3_taper_len), z_axis
        )
        plug = cap.fuse(shaft).fuse(tip)
        dots = _make_dots_row(idx, r=0.42, depth=p.label_depth + 0.15, pitch=1.20)
        dots.translate(FreeCAD.Vector(0.0, 0.0, -0.05))
        plugs[f"S3_Plug_{idx}"] = plug.cut(dots)

    return {"S3_Base_Bar": base_bar, "S3_Standoff": standoff, **plugs}


# ---------------------------------------------------------------------------
# Helpers for Docking & Mandatory Pre-Export B-Rep Self-Check Assertions
# ---------------------------------------------------------------------------
def _dock_d1_cam_pin(
    pin_flat: Part.Shape,
    z_lock: float,
    rot_deg: float,
    y_head_top: float = 4.90,
    p: MechParams = P,
) -> Part.Shape:
    shp = pin_flat.copy()
    shp.translate(FreeCAD.Vector(0.0, 0.0, -p.d1_pin_th / 2.0))
    shp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 1, 0), 90.0)
    shp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 180.0)
    if rot_deg != 0.0:
        shp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 1, 0), rot_deg)
    shp.translate(FreeCAD.Vector(0.0, y_head_top, z_lock))
    return shp


def _dock_d3_taper_pin(pin_cap_down: Part.Shape, z_lock: float) -> Part.Shape:
    shp = pin_cap_down.copy()
    shp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 90.0)
    shp.translate(FreeCAD.Vector(0.0, 5.00, z_lock))
    return shp


def _dock_plug_in_socket(plug_shp: Part.Shape, cx: float, cy: float, z_pcb_top: float, p: MechParams = P) -> Part.Shape:
    shp = plug_shp.copy()
    shp.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
    shp.translate(FreeCAD.Vector(cx, cy, z_pcb_top + p.plug_cap_h))
    return shp


def _measure_slot_width_at_y(wing_shape: Part.Shape, y: float, z_slice: float) -> float:
    slab = Part.makeBox(30.0, 0.002, 0.60, FreeCAD.Vector(-15.0, y - 0.001, z_slice))
    inter = wing_shape.common(slab)
    xs = sorted(set(round(v.Point.x, 4) for v in inter.Vertexes if abs(v.Point.x) < 10.5))
    assert len(xs) >= 2, f"Failed to slice wing slot at y={y}, z={z_slice}: xs={xs}"
    return float(max(xs) - min(xs))


def run_pre_export_assertions(
    d1: dict[str, Part.Shape],
    d2: dict[str, Part.Shape],
    d3: dict[str, Part.Shape],
    s1: dict[str, Part.Shape],
    s2: dict[str, Part.Shape],
    s3: dict[str, Part.Shape],
    p: MechParams = P,
) -> None:
    """Fail immediately if any Rev 2 B-Rep wing width, key clearance, D1 kinematic, or PCB rule fails."""
    print("=== Running Pre-Export B-Rep Assertions ===")

    # 1. Wing Slot Width Assertion (all D1, D2, D3 Base & Lid blocks)
    wing_checks = [
        ("D1_Wing_Base", d1["D1_Wing_Base"], 13.0),
        ("D1_Wing_Lid_Asm", d1["D1_Wing_Lid_Asm"], 28.0),
        ("D2_Wing_Base", d2["D2_Wing_Base"], 13.0),
        ("D2_Wing_Lid_Asm", d2["D2_Wing_Lid_Asm"], 28.0),
        ("D3_Wing_Base", d3["D3_Wing_Base"], 13.0),
        ("D3_Wing_Lid_Asm", d3["D3_Wing_Lid_Asm"], 28.0),
    ]
    for wname, wshp, z_probe in wing_checks:
        w_floor = _measure_slot_width_at_y(wshp, 0.005, z_probe)
        w_mouth = _measure_slot_width_at_y(wshp, p.wing_dx - 0.005, z_probe)
        assert 11.98 <= w_floor <= 12.02, f"{wname} floor width {w_floor:.4f} outside [11.98, 12.02]"
        assert 7.98 <= w_mouth <= 8.02, f"{wname} mouth width {w_mouth:.4f} outside [7.98, 8.02]"
        print(f"  [PASS] WingSlot {wname}: floor={w_floor:.4f} mm, mouth={w_mouth:.4f} mm")

    # 2. Key-to-Wing Clearance Assertion (D1, D2a, D2b, D3)
    key_wing_cases = [
        ("D1_Key", _dock_flat_key(d1["D1_Key"], p.key_seat_z + 0.25, p), d1["D1_Wing_Base"], d1["D1_Wing_Lid_Asm"]),
        ("D2a_Key_SoftDetent", _dock_d2_key(d2["D2a_Key_SoftDetent"], p.key_seat_z + 0.25, p), d2["D2_Wing_Base"], d2["D2_Wing_Lid_Asm"]),
        ("D2b_Key_PositiveLock", _dock_d2_key(d2["D2b_Key_PositiveLock"], p.key_seat_z + 0.25, p), d2["D2_Wing_Base"], d2["D2_Wing_Lid_Asm"]),
        ("D3_Key", _dock_flat_key(d3["D3_Key"], p.key_seat_z + 0.25, p), d3["D3_Wing_Base"], d3["D3_Wing_Lid_Asm"]),
    ]
    for kname, kdock, wbase, wlid in key_wing_cases:
        vb = kdock.common(wbase).Volume
        vl = kdock.common(wlid).Volume
        db = float(kdock.distToShape(wbase)[0])
        dl = float(kdock.distToShape(wlid)[0])
        assert vb <= 1e-4 and vl <= 1e-4, f"{kname} collision base={vb:.4f}, lid={vl:.4f}"
        assert db >= 0.16 and dl >= 0.16, f"{kname} clearance base={db:.4f}, lid={dl:.4f} < 0.16 mm"
        print(f"  [PASS] KeyWing {kname}: vol=0.0000 mm^3, dist_base={db:.4f} mm, dist_lid={dl:.4f} mm")

    # 3. D1 Bayonet 3-State Kinematic Assertion (D1_CamPin_N2)
    d1_key_docked = _dock_flat_key(d1["D1_Key"], p.key_seat_z, p)
    n2_pin = d1["D1_CamPin_N2"]
    # State 1: 0-deg Insertion sweep across key & wall keyholes
    min_ins_dist = 999.0
    for y_top in (8.00, 6.50, 5.50, 4.90):
        swept = _dock_d1_cam_pin(n2_pin, p.base_lock_z, rot_deg=0.0, y_head_top=y_top, p=p)
        v_key = swept.common(d1_key_docked).Volume
        v_wall = swept.common(d1["D1_Wing_Base"]).Volume
        assert v_key <= 1e-4 and v_wall <= 1e-4, (
            f"D1 State 1 (0-deg) @ y_top={y_top}: col key={v_key:.4f}, wall={v_wall:.4f}"
        )
        # Check radial/corner clearance of T-lug inside key & wall keyholes during passage
        d_key = float(swept.distToShape(d1_key_docked)[0]) if y_top > 5.0 else min_ins_dist
        # Also slice T-lug portion alone at y_top=4.90 inside wall keyhole
        if y_top > 5.0:
            min_ins_dist = min(min_ins_dist, d_key)
    # Also isolate T-lug inside wall bridge at Y=[-1.70..-0.10] and inside key body at Y=[0.40..3.00]
    swept_in_key = _dock_d1_cam_pin(n2_pin, p.base_lock_z, rot_deg=0.0, y_head_top=6.60, p=p)
    d_lug_key = float(swept_in_key.distToShape(d1_key_docked)[0])
    swept_in_wall = _dock_d1_cam_pin(n2_pin, p.base_lock_z, rot_deg=0.0, y_head_top=7.00, p=p)
    d_lug_wall = float(swept_in_wall.distToShape(d1["D1_Wing_Base"])[0])
    assert d_lug_key >= 0.20 and d_lug_wall >= 0.20, (
        f"D1 State 1 T-lug clearance key={d_lug_key:.4f}, wall={d_lug_wall:.4f} < 0.20 mm"
    )
    print(f"  [PASS] D1 State 1 (0-deg Insertion): vol=0.0000 mm^3, d_key={d_lug_key:.4f} mm, d_wall={d_lug_wall:.4f} mm")

    # State 2: 0-deg Head Positive Stop over 4.30 mm slot
    stop_per_end = (p.d1_pin_head_w - p.d1_slot_l) / 2.0
    assert stop_per_end >= 0.35 - 1e-6, f"D1 head positive stop {stop_per_end:.4f} < 0.35 mm/end"
    overpush = _dock_d1_cam_pin(n2_pin, p.base_lock_z, rot_deg=0.0, y_head_top=4.40, p=p)
    stop_vol = overpush.common(d1_key_docked).Volume
    assert stop_vol > 0.10, f"D1 State 2 positive head stop check did not contact key floor ({stop_vol:.4f})"
    print(f"  [PASS] D1 State 2 (0-deg Head Positive Stop): {stop_per_end:.4f} mm/end, stop_contact={stop_vol:.4f} mm^3")

    # State 3: 90-deg Locked Deadbolt behind 2.15 mm cam dwell (Y_lug = [-3.77 .. -2.17])
    y_head_state3 = -2.17 + p.d1_neck_sweep[1] + p.d1_pin_head_d  # 4.68 mm
    locked_n2 = _dock_d1_cam_pin(n2_pin, p.base_lock_z, rot_deg=90.0, y_head_top=y_head_state3, p=p)
    v_lock_cav = locked_n2.common(d1["D1_Wing_Base"]).Volume
    assert v_lock_cav <= 1e-4, f"D1 State 3 (90-deg locked) collides with cavity wall: {v_lock_cav:.4f} mm^3"
    overlap_per_ear = (p.d1_pin_lug_w - p.d1_slot_w) / 2.0
    assert overlap_per_ear >= 0.65 - 1e-6, f"D1 T-lug deadbolt overlap {overlap_per_ear:.4f} < 0.65 mm/ear"
    # Verify actual solid ear projection into rear cavity flanks outside |X| > 1.25 mm
    ear_probe_pos = _box(1.25, 1.95, -3.77, -2.17, p.base_lock_z - 0.85, p.base_lock_z + 0.85)
    ear_vol = locked_n2.common(ear_probe_pos).Volume
    assert ear_vol > 0.50, f"D1 State 3 ear probe missing deadbolt engagement ({ear_vol:.4f} mm^3)"
    print(f"  [PASS] D1 State 3 (90-deg Locked Deadbolt): cav_col=0.0000 mm^3, ear_overlap={overlap_per_ear:.4f} mm/ear, ear_vol={ear_vol:.4f} mm^3")

    # 4. Real M2.5 (Dia 2.75 mm) FR-4 PCB Pass-Through Check
    pcb_mock = _box(-8.0, 8.0, -8.0, 8.0, 0.0, 1.60).cut(
        Part.makeCylinder(p.pcb_real_m25_d / 2.0, 2.0, FreeCAD.Vector(0, 0, -0.20), FreeCAD.Vector(0, 0, 1))
    )
    for pname, pshp in [("S1_Plug", s1["S1_Plug"]), ("S2_Plug", s2["S2_Plug"]), ("S3_Plug_3", s3["S3_Plug_3"])]:
        pdock = _dock_plug_in_socket(pshp, 0.0, 0.0, 1.60 + 0.20, p=p)
        v_pcb = pdock.common(pcb_mock).Volume
        d_pcb = float(pdock.distToShape(pcb_mock)[0])
        assert v_pcb <= 1e-4, f"{pname} collides with real Dia 2.75 mm PCB hole ({v_pcb:.4f} mm^3)"
        assert d_pcb >= 0.14, f"{pname} radial clearance inside Dia 2.75 mm PCB hole {d_pcb:.4f} < 0.14 mm"
        print(f"  [PASS] Real M2.5 PCB (Dia 2.75 mm) {pname}: vol=0.0000 mm^3, clearance={d_pcb:.4f} mm")


def main() -> int:
    out_dir = Path(__file__).resolve().parent
    stl_dir = out_dir / "stl"
    step_dir = out_dir / "step"
    stl_dir.mkdir(parents=True, exist_ok=True)
    step_dir.mkdir(parents=True, exist_ok=True)

    doc = FreeCAD.newDocument("Mechanism_Eval_Suite")

    d1 = build_d1_station(P)
    d2 = build_d2_station(P)
    d3 = build_d3_station(P)
    pcb_gauge = build_pcb_m25_gauge(P)
    s1 = build_s1_station(P)
    s2 = build_s2_station(P)
    s3 = build_s3_station(P)

    printable_parts: list[tuple[str, Part.Shape]] = [
        # Plate 1 — Dovetail Locks (16 parts)
        ("D1_Wing_Base", d1["D1_Wing_Base"]),
        ("D1_Wing_Lid", d1["D1_Wing_Lid"]),
        ("D1_Key", d1["D1_Key"]),
        ("D1_CamPin_N1", d1["D1_CamPin_N1"]),
        ("D1_CamPin_N2", d1["D1_CamPin_N2"]),
        ("D1_CamPin_N3", d1["D1_CamPin_N3"]),
        ("D2_Wing_Base", d2["D2_Wing_Base"]),
        ("D2_Wing_Lid", d2["D2_Wing_Lid"]),
        ("D2a_Key_SoftDetent", d2["D2a_Key_SoftDetent"]),
        ("D2b_Key_PositiveLock", d2["D2b_Key_PositiveLock"]),
        ("D3_Wing_Base", d3["D3_Wing_Base"]),
        ("D3_Wing_Lid", d3["D3_Wing_Lid"]),
        ("D3_Key", d3["D3_Key"]),
        ("D3_TaperPin_M1", d3["D3_TaperPin_M1"]),
        ("D3_TaperPin_M2", d3["D3_TaperPin_M2"]),
        ("D3_TaperPin_M3", d3["D3_TaperPin_M3"]),
        # Plate 2 — Standoffs, Plugs & PCB Gauge (16 parts)
        ("PCB_M25_Hole_Gauge", pcb_gauge),
        ("S1_Base_Bar", s1["S1_Base_Bar"]),
        ("S1_Standoff_1", s1["S1_Standoff_1"]),
        ("S1_Standoff_2", s1["S1_Standoff_2"]),
        ("S1_Standoff_3", s1["S1_Standoff_3"]),
        ("S1_Plug", s1["S1_Plug"]),
        ("S2_Base_Bar", s2["S2_Base_Bar"]),
        ("S2_Standoff_1", s2["S2_Standoff_1"]),
        ("S2_Standoff_2", s2["S2_Standoff_2"]),
        ("S2_Standoff_3", s2["S2_Standoff_3"]),
        ("S2_Plug", s2["S2_Plug"]),
        ("S3_Base_Bar", s3["S3_Base_Bar"]),
        ("S3_Standoff", s3["S3_Standoff"]),
        ("S3_Plug_1", s3["S3_Plug_1"]),
        ("S3_Plug_2", s3["S3_Plug_2"]),
        ("S3_Plug_3", s3["S3_Plug_3"]),
    ]

    # Mandatory pre-export B-Rep validation before writing any STL/STEP
    run_pre_export_assertions(d1, d2, d3, s1, s2, s3, P)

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

    # Assemble & Dock Verification Objects cleanly in assembly frames (offset along +X per station)
    y_head_s3 = -2.17 + P.d1_neck_sweep[1] + P.d1_pin_head_d
    docked_objs = [
        ("D1_Lid_Asm_Docked", d1["D1_Wing_Lid_Asm"], 0.0),
        ("D1_Key_Docked", _dock_flat_key(d1["D1_Key"], P.key_seat_z, P), 0.0),
        ("D1_CamPin_N2_Unlocked_Docked", _dock_d1_cam_pin(d1["D1_CamPin_N2"], P.base_lock_z, 0.0, 4.90, P), 0.0),
        ("D1_CamPin_N2_Locked_IntCheck", _dock_d1_cam_pin(d1["D1_CamPin_N2"], P.base_lock_z, 90.0, y_head_s3, P), 0.0),
        ("D1_CamPin_N3_Locked_Docked", _dock_d1_cam_pin(d1["D1_CamPin_N3"], P.lid_lock_z, 90.0, 4.90, P), 0.0),
        ("D2_Lid_Asm_Docked", d2["D2_Wing_Lid_Asm"], 50.0),
        ("D2a_Key_Docked", _dock_d2_key(d2["D2a_Key_SoftDetent"], P.key_seat_z + 0.25, P), 50.0),
        ("D2b_Key_Docked", _dock_d2_key(d2["D2b_Key_PositiveLock"], P.key_seat_z + 0.25, P), 50.0),
        ("D3_Lid_Asm_Docked", d3["D3_Wing_Lid_Asm"], 100.0),
        ("D3_Key_Docked", _dock_flat_key(d3["D3_Key"], P.key_seat_z, P), 100.0),
        ("D3_TaperPin_M1_Docked", _dock_d3_taper_pin(d3["D3_TaperPin_M1"], P.base_lock_z), 100.0),
        ("D3_TaperPin_M2_PreloadCheck", _dock_d3_taper_pin(d3["D3_TaperPin_M2"], P.lid_lock_z), 100.0),
    ]
    for name, shp, dx in docked_objs:
        s = shp.copy()
        if dx:
            s.translate(FreeCAD.Vector(dx, 0.0, 0.0))
        doc.addObject("Part::Feature", name).Shape = s

    d2_base_asm = d2["D2_Wing_Base"].copy()
    d2_base_asm.translate(FreeCAD.Vector(50.0, 0.0, 0.0))
    doc.addObject("Part::Feature", "D2_Base_Asm_Docked").Shape = d2_base_asm

    d3_base_asm = d3["D3_Wing_Base"].copy()
    d3_base_asm.translate(FreeCAD.Vector(100.0, 0.0, 0.0))
    doc.addObject("Part::Feature", "D3_Base_Asm_Docked").Shape = d3_base_asm

    # Plate 2 gauge pass-through verification (+0.20 mm axial lift so distToShape measures radial clearance)
    doc.addObject("Part::Feature", "S1_Plug_In_Gauge_285_Docked").Shape = _dock_plug_in_socket(s1["S1_Plug"], 8.0, 5.5, 1.50 + 0.20, P)
    doc.addObject("Part::Feature", "S2_Plug_In_Gauge_295_Docked").Shape = _dock_plug_in_socket(s2["S2_Plug"], 20.0, 5.5, 1.50 + 0.20, P)
    doc.addObject("Part::Feature", "S3_Plug_In_Gauge_305_Docked").Shape = _dock_plug_in_socket(s3["S3_Plug_2"], 32.0, 5.5, 1.50 + 0.20, P)
    doc.addObject("Part::Feature", "S2_Plug_In_285_Check").Shape = _dock_plug_in_socket(s2["S2_Plug"], 8.0, 5.5, 1.50 + 0.20, P)
    doc.addObject("Part::Feature", "S3_Plug3_In_285_Check").Shape = _dock_plug_in_socket(s3["S3_Plug_3"], 8.0, 5.5, 1.50 + 0.20, P)

    def _dock_ped_stack(
        bar_shp: Part.Shape,
        ped_x: float,
        standoff_shp: Part.Shape,
        plug_shp: Part.Shape,
        y_off: float,
        pcb_th: float = 1.50,
    ) -> tuple[Part.Shape, Part.Shape, Part.Shape]:
        b = bar_shp.copy()
        b.translate(FreeCAD.Vector(0.0, y_off, 0.0))
        st = standoff_shp.copy()
        st.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 180.0)
        z_pcb1_top = P.floor_th + P.ped_h + pcb_th
        st.translate(FreeCAD.Vector(ped_x, 7.8 + y_off, z_pcb1_top + P.standoff_h))
        pl = _dock_plug_in_socket(plug_shp, ped_x, 7.8 + y_off, z_pcb1_top + P.standoff_h + pcb_th, P)
        return b, st, pl

    s1_b_stk, s1_st_stk, s1_pl_stk = _dock_ped_stack(s1["S1_Base_Bar"], 36.0, s1["S1_Standoff_3"], s1["S1_Plug"], 40.0)
    s2_b_stk, s2_st_stk, s2_pl_stk = _dock_ped_stack(s2["S2_Base_Bar"], 36.0, s2["S2_Standoff_3"], s2["S2_Plug"], 65.0)
    s3_b_stk, s3_st_stk, s3_pl_stk = _dock_ped_stack(s3["S3_Base_Bar"], 8.0, s3["S3_Standoff"], s3["S3_Plug_2"], 90.0)
    _, s1_st1_stk, _ = _dock_ped_stack(s1["S1_Base_Bar"], 8.0, s1["S1_Standoff_1"], s1["S1_Plug"], 40.0)
    _, s1_st2_stk, _ = _dock_ped_stack(s1["S1_Base_Bar"], 22.0, s1["S1_Standoff_2"], s1["S1_Plug"], 40.0)

    for nm, shp in [
        ("S1_Bar_Verify", s1_b_stk),
        ("S1_Standoff3_Docked", s1_st_stk),
        ("S1_Plug_Docked", s1_pl_stk),
        ("S2_Bar_Verify", s2_b_stk),
        ("S2_Standoff3_Docked", s2_st_stk),
        ("S2_Plug_Docked", s2_pl_stk),
        ("S3_Bar_Verify", s3_b_stk),
        ("S3_Standoff_Docked", s3_st_stk),
        ("S3_Plug2_Docked", s3_pl_stk),
    ]:
        doc.addObject("Part::Feature", nm).Shape = shp

    print(f"Intentional S1_Standoff_1 (#1 Dia 2.30 rib) burnish volume: {s1_b_stk.common(s1_st1_stk).Volume:.4f} mm^3")
    print(f"Intentional S1_Standoff_2 (#2 Dia 2.40 rib) burnish volume: {s1_b_stk.common(s1_st2_stk).Volume:.4f} mm^3")
    print(f"Intentional D3_TaperPin_M2 wedge volume: {doc.getObject('D3_Lid_Asm_Docked').Shape.common(doc.getObject('D3_TaperPin_M2_PreloadCheck').Shape).Volume:.4f} mm^3")

    doc.recompute()
    fcstd_path = out_dir / "Mechanism_Eval_Suite.FCStd"
    doc.saveAs(str(fcstd_path))

    asm_step_path = out_dir / "Mechanism_Eval_Suite_Assembly.step"
    export_assembly_step(step_objs, asm_step_path)

    pairs = [
        ["D1_Wing_Base", "D1_Lid_Asm_Docked"],
        ["D1_Key_Docked", "D1_Wing_Base"],
        ["D1_Key_Docked", "D1_Lid_Asm_Docked"],
        ["D1_CamPin_N2_Unlocked_Docked", "D1_Wing_Base"],
        ["D1_CamPin_N2_Unlocked_Docked", "D1_Key_Docked"],
        ["D1_CamPin_N2_Locked_IntCheck", "D1_Wing_Base"],
        ["D1_CamPin_N3_Locked_Docked", "D1_Lid_Asm_Docked"],
        ["D1_CamPin_N3_Locked_Docked", "D1_Key_Docked"],
        ["D2_Base_Asm_Docked", "D2_Lid_Asm_Docked"],
        ["D2a_Key_Docked", "D2_Base_Asm_Docked"],
        ["D2a_Key_Docked", "D2_Lid_Asm_Docked"],
        ["D2b_Key_Docked", "D2_Base_Asm_Docked"],
        ["D2b_Key_Docked", "D2_Lid_Asm_Docked"],
        ["D3_Base_Asm_Docked", "D3_Lid_Asm_Docked"],
        ["D3_Key_Docked", "D3_Base_Asm_Docked"],
        ["D3_Key_Docked", "D3_Lid_Asm_Docked"],
        ["D3_TaperPin_M1_Docked", "D3_Base_Asm_Docked"],
        ["D3_TaperPin_M1_Docked", "D3_Key_Docked"],
        ["S1_Plug_In_Gauge_285_Docked", "PCB_M25_Hole_Gauge"],
        ["S2_Plug_In_Gauge_295_Docked", "PCB_M25_Hole_Gauge"],
        ["S3_Plug_In_Gauge_305_Docked", "PCB_M25_Hole_Gauge"],
        ["S2_Plug_In_285_Check", "PCB_M25_Hole_Gauge"],
        ["S3_Plug3_In_285_Check", "PCB_M25_Hole_Gauge"],
        ["S1_Standoff3_Docked", "S1_Bar_Verify"],
        ["S1_Plug_Docked", "S1_Standoff3_Docked"],
        ["S2_Standoff3_Docked", "S2_Bar_Verify"],
        ["S2_Plug_Docked", "S2_Standoff3_Docked"],
        ["S3_Standoff_Docked", "S3_Bar_Verify"],
        ["S3_Plug2_Docked", "S3_Standoff_Docked"],
    ]
    (out_dir / "verify_mech_pairs.json").write_text(json.dumps(pairs, indent=2), encoding="utf-8")

    clearance_checks = [
        ["D1_Key_Docked", "D1_Wing_Base", 0.015],
        ["D1_Key_Docked", "D1_Lid_Asm_Docked", 0.16],
        ["D2a_Key_Docked", "D2_Base_Asm_Docked", 0.16],
        ["D2b_Key_Docked", "D2_Base_Asm_Docked", 0.16],
        ["D2a_Key_Docked", "D2_Lid_Asm_Docked", 0.16],
        ["D3_Key_Docked", "D3_Base_Asm_Docked", 0.015],
        ["D3_Key_Docked", "D3_Lid_Asm_Docked", 0.16],
        ["D3_TaperPin_M1_Docked", "D3_Key_Docked", 0.19],
        ["S1_Plug_In_Gauge_285_Docked", "PCB_M25_Hole_Gauge", 0.18],
        ["S2_Plug_In_285_Check", "PCB_M25_Hole_Gauge", 0.18],
        ["S3_Plug3_In_285_Check", "PCB_M25_Hole_Gauge", 0.18],
        ["S1_Plug_Docked", "S1_Standoff3_Docked", 0.04],
        ["S3_Standoff_Docked", "S3_Bar_Verify", 0.45],
        ["S3_Plug2_Docked", "S3_Standoff_Docked", 0.10],
    ]
    (out_dir / "verify_mech_clearance.json").write_text(
        json.dumps(clearance_checks, indent=2), encoding="utf-8"
    )

    print("Generated 32 paired printable Rev 2 parts in stl/ & step/")
    print(f"Saved FCStd: {fcstd_path.name}")
    print(f"Saved STEP:  {asm_step_path.name}")
    FreeCAD.closeDocument(doc.Name)
    return 0


if __name__ == "__main__":
    sys.exit(main())

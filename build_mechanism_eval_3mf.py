#!/usr/bin/env python3
"""Generate dual 2-plate Bambu Studio X1C .3mf projects for the Mechanism Eval Suite.

Creates:
- `Mechanism_Eval_Plate_PLA_Test.3mf` (PLA-HW X1C profile: 210/205 C nozzle, 100% part fan, 50/45% Aux)
- `Mechanism_Eval_Plate_Engineering_ASA.3mf` (2026-12-08 SUNLU ASA baseline: 262 C nozzle, 100 C bed,
  0% Aux fan, 10-20% part fan, 14 mm^3/s volumetric limit, 5-8 mm outer brims)

Plate 1 = Dovetail Locks (D1, D2, D3 — 22 instances)
Plate 2 = Standoffs, Plugs & PCB M2.5 Gauge (Gauge, S1, S2, S3 — 21 instances)
"""

from __future__ import annotations

import json
import os
import struct
import uuid
import zipfile
import zlib
from dataclasses import dataclass
from pathlib import Path

DEFAULT_DATE = "2026-12-10"
APP_VERSION = "BambuStudio-02.09.02.62"
PLATE_SIZE_MM = 256.0
PLATE2_WORLD_X_OFFSET = 307.2

# Safe X1C printable margin (strictly clear of 0..18 x 0..28 cutter zone & purge strip)
SAFE_X_MIN = 18.0
SAFE_X_MAX = 242.0
SAFE_Y_MIN = 30.0
SAFE_Y_MAX = 242.0
MIN_INTER_BRIM_GAP_MM = 1.0

EXTRUDER_COLORS = {
    1: (46, 134, 171),   # #2E86AB Main Blocks / Wing Halves / Base Bars / Gauge
    2: (246, 174, 45),   # #F6AE2D Keys / Standoffs / Locking Pins & Plugs
}


@dataclass(frozen=True)
class MeshData:
    vertices: list[tuple[float, float, float]]
    triangles: list[tuple[int, int, int]]
    dx: float
    dy: float
    dz: float
    volume_mm3: float


@dataclass(frozen=True)
class MechPartSpec:
    name: str
    stl_stem: str
    extruder: int
    plate: int
    positions: tuple[tuple[float, float], ...]
    wall_loops: int
    pla_brim_type: str = "no_brim"
    pla_brim_width: float = 0.0
    pla_brim_gap: float = 0.10
    asa_brim_type: str = "outer_only"
    asa_brim_width: float = 5.0
    asa_brim_gap: float = 0.10
    slow_pin_z_range: tuple[float, float] | None = None


PART_SPECS: tuple[MechPartSpec, ...] = (
    # ---------------- PLATE 1 — Dovetail Locks (22 instances) ----------------
    MechPartSpec(
        "D1_Wing_Lid", "D1_Wing_Lid", extruder=1, plate=1, positions=((50.0, 212.0),), wall_loops=6
    ),
    MechPartSpec(
        "D2_Wing_Lid", "D2_Wing_Lid", extruder=1, plate=1, positions=((120.0, 212.0),), wall_loops=6
    ),
    MechPartSpec(
        "D3_Wing_Lid", "D3_Wing_Lid", extruder=1, plate=1, positions=((190.0, 212.0),), wall_loops=6
    ),
    MechPartSpec(
        "D1_Wing_Base", "D1_Wing_Base", extruder=1, plate=1, positions=((50.0, 166.0),), wall_loops=6
    ),
    MechPartSpec(
        "D2_Wing_Base", "D2_Wing_Base", extruder=1, plate=1, positions=((120.0, 166.0),), wall_loops=6
    ),
    MechPartSpec(
        "D3_Wing_Base", "D3_Wing_Base", extruder=1, plate=1, positions=((190.0, 166.0),), wall_loops=6
    ),
    MechPartSpec(
        "D1_Key", "D1_Key", extruder=2, plate=1, positions=((40.0, 112.0),), wall_loops=6
    ),
    MechPartSpec(
        "D2a_Key_SoftDetent", "D2a_Key_SoftDetent", extruder=2, plate=1, positions=((88.0, 112.0),), wall_loops=6
    ),
    MechPartSpec(
        "D2b_Key_PositiveLock", "D2b_Key_PositiveLock", extruder=2, plate=1, positions=((136.0, 112.0),), wall_loops=6
    ),
    MechPartSpec(
        "D3_Key", "D3_Key", extruder=2, plate=1, positions=((184.0, 112.0),), wall_loops=6
    ),
    MechPartSpec(
        "D1_CamPin_N1", "D1_CamPin_N1", extruder=2, plate=1, positions=((32.0, 68.0), (52.0, 68.0)), wall_loops=6
    ),
    MechPartSpec(
        "D1_CamPin_N2", "D1_CamPin_N2", extruder=2, plate=1, positions=((72.0, 68.0), (92.0, 68.0)), wall_loops=6
    ),
    MechPartSpec(
        "D1_CamPin_N3", "D1_CamPin_N3", extruder=2, plate=1, positions=((112.0, 68.0), (132.0, 68.0)), wall_loops=6
    ),
    MechPartSpec(
        "D3_TaperPin_M1",
        "D3_TaperPin_M1",
        extruder=2,
        plate=1,
        positions=((34.0, 42.0), (62.0, 42.0)),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(1.60, 8.90),
    ),
    MechPartSpec(
        "D3_TaperPin_M2",
        "D3_TaperPin_M2",
        extruder=2,
        plate=1,
        positions=((90.0, 42.0), (118.0, 42.0)),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(1.60, 8.90),
    ),
    MechPartSpec(
        "D3_TaperPin_M3",
        "D3_TaperPin_M3",
        extruder=2,
        plate=1,
        positions=((146.0, 42.0), (174.0, 42.0)),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(1.60, 8.90),
    ),
    # ---------------- PLATE 2 — Standoffs, Plugs & PCB Gauge (21 instances) ----------------
    MechPartSpec(
        "PCB_M25_Hole_Gauge", "PCB_M25_Hole_Gauge", extruder=1, plate=2, positions=((128.0, 220.0),), wall_loops=6
    ),
    MechPartSpec(
        "S1_Base_Bar", "S1_Base_Bar", extruder=1, plate=2, positions=((52.0, 180.0),), wall_loops=6
    ),
    MechPartSpec(
        "S2_Base_Bar", "S2_Base_Bar", extruder=1, plate=2, positions=((128.0, 180.0),), wall_loops=6
    ),
    MechPartSpec(
        "S3_Base_Bar", "S3_Base_Bar", extruder=1, plate=2, positions=((198.0, 180.0),), wall_loops=6
    ),
    MechPartSpec(
        "S1_Standoff_1",
        "S1_Standoff_1",
        extruder=2,
        plate=2,
        positions=((32.0, 132.0),),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(15.00, 20.80),
    ),
    MechPartSpec(
        "S1_Standoff_2",
        "S1_Standoff_2",
        extruder=2,
        plate=2,
        positions=((58.0, 132.0),),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(15.00, 20.80),
    ),
    MechPartSpec(
        "S1_Standoff_3",
        "S1_Standoff_3",
        extruder=2,
        plate=2,
        positions=((84.0, 132.0),),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(15.00, 20.80),
    ),
    MechPartSpec(
        "S2_Standoff_1",
        "S2_Standoff_1",
        extruder=2,
        plate=2,
        positions=((110.0, 132.0),),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(15.00, 20.80),
    ),
    MechPartSpec(
        "S2_Standoff_2",
        "S2_Standoff_2",
        extruder=2,
        plate=2,
        positions=((136.0, 132.0),),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(15.00, 20.80),
    ),
    MechPartSpec(
        "S2_Standoff_3",
        "S2_Standoff_3",
        extruder=2,
        plate=2,
        positions=((162.0, 132.0),),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(15.00, 20.80),
    ),
    MechPartSpec(
        "S3_Standoff",
        "S3_Standoff",
        extruder=2,
        plate=2,
        positions=((188.0, 132.0), (214.0, 132.0)),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(15.00, 20.80),
    ),
    MechPartSpec(
        "S1_Plug",
        "S1_Plug",
        extruder=2,
        plate=2,
        positions=((30.0, 80.0), (55.0, 80.0), (80.0, 80.0)),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(2.00, 7.80),
    ),
    MechPartSpec(
        "S2_Plug",
        "S2_Plug",
        extruder=2,
        plate=2,
        positions=((105.0, 80.0), (130.0, 80.0), (155.0, 80.0)),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(2.00, 7.80),
    ),
    MechPartSpec(
        "S3_Plug_1",
        "S3_Plug_1",
        extruder=2,
        plate=2,
        positions=((180.0, 80.0),),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(2.00, 7.50),
    ),
    MechPartSpec(
        "S3_Plug_2",
        "S3_Plug_2",
        extruder=2,
        plate=2,
        positions=((205.0, 80.0),),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(2.00, 7.50),
    ),
    MechPartSpec(
        "S3_Plug_3",
        "S3_Plug_3",
        extruder=2,
        plate=2,
        positions=((230.0, 80.0),),
        wall_loops=3,
        pla_brim_type="outer_only",
        pla_brim_width=8.0,
        pla_brim_gap=0.0,
        asa_brim_width=8.0,
        asa_brim_gap=0.0,
        slow_pin_z_range=(2.00, 7.50),
    ),
)


def _det_uuid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"plopli.mechanism_eval.{seed}"))


def _read_stl_mesh(path: Path) -> MeshData:
    data = path.read_bytes()
    vertices: list[tuple[float, float, float]] = []
    triangles: list[tuple[int, int, int]] = []
    vmap: dict[tuple[float, float, float], int] = {}

    def _add_vertex(x: float, y: float, z: float) -> int:
        key = (round(x, 6), round(y, 6), round(z, 6))
        idx = vmap.get(key)
        if idx is None:
            idx = len(vertices)
            vertices.append((float(x), float(y), float(z)))
            vmap[key] = idx
        return idx

    is_binary = len(data) >= 84 and (84 + struct.unpack("<I", data[80:84])[0] * 50) == len(data)
    if not is_binary:
        raise ValueError(f"Expected binary STL: {path}")
    tri_count = struct.unpack("<I", data[80:84])[0]
    offset = 84
    raw_vol6 = 0.0
    for _ in range(tri_count):
        _, _, _, x1, y1, z1, x2, y2, z2, x3, y3, z3, _ = struct.unpack_from("<12fH", data, offset)
        offset += 50
        triangles.append((_add_vertex(x1, y1, z1), _add_vertex(x2, y2, z2), _add_vertex(x3, y3, z3)))
        raw_vol6 += (
            x1 * (y2 * z3 - y3 * z2)
            - y1 * (x2 * z3 - x3 * z2)
            + z1 * (x2 * y3 - x3 * y2)
        )

    xs = [v[0] for v in vertices]
    ys = [v[1] for v in vertices]
    zs = [v[2] for v in vertices]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    zmin, zmax = min(zs), max(zs)
    assert abs(zmin) <= 1e-3, f"{path.name} STL ZMin={zmin:.4f} != 0.00"
    cx, cy, cz = (xmin + xmax) / 2.0, (ymin + ymax) / 2.0, (zmin + zmax) / 2.0
    centered = [(x - cx, y - cy, z - cz) for x, y, z in vertices]
    return MeshData(centered, triangles, xmax - xmin, ymax - ymin, zmax - zmin, abs(raw_vol6) / 6.0)


def _load_meshes(stl_dir: Path) -> dict[str, MeshData]:
    return {spec.name: _read_stl_mesh(stl_dir / f"{spec.stl_stem}.stl") for spec in PART_SPECS}


def _brim_params(spec: MechPartSpec, mode: str) -> tuple[str, float, float]:
    if mode == "asa":
        return spec.asa_brim_type, spec.asa_brim_width, spec.asa_brim_gap
    return spec.pla_brim_type, spec.pla_brim_width, spec.pla_brim_gap


def _verify_layout(meshes: dict[str, MeshData], mode: str) -> None:
    for plate in (1, 2):
        boxes: list[tuple[str, float, float, float, float]] = []
        for spec in PART_SPECS:
            if spec.plate != plate:
                continue
            mesh = meshes[spec.name]
            btype, bwidth, _ = _brim_params(spec, mode)
            pad = bwidth if btype != "no_brim" else 0.0
            for idx, (cx, cy) in enumerate(spec.positions):
                x0 = cx - mesh.dx / 2.0 - pad
                x1 = cx + mesh.dx / 2.0 + pad
                y0 = cy - mesh.dy / 2.0 - pad
                y1 = cy + mesh.dy / 2.0 + pad
                assert x0 >= SAFE_X_MIN and x1 <= SAFE_X_MAX, (
                    f"[{mode}] P{plate} {spec.name}[{idx}] X=[{x0:.2f},{x1:.2f}] out of bounds"
                )
                assert y0 >= SAFE_Y_MIN and y1 <= SAFE_Y_MAX, (
                    f"[{mode}] P{plate} {spec.name}[{idx}] Y=[{y0:.2f},{y1:.2f}] out of bounds"
                )
                assert not (x0 < 18.0 and y0 < 28.0), f"{spec.name}[{idx}] enters X1C cutter zone"
                for other, ox0, ox1, oy0, oy1 in boxes:
                    gap_x = max(x0 - ox1, ox0 - x1)
                    gap_y = max(y0 - oy1, oy0 - y1)
                    clearance = max(gap_x, gap_y)
                    assert clearance >= MIN_INTER_BRIM_GAP_MM - 1e-4, (
                        f"[{mode}] P{plate} {spec.name}[{idx}] vs {other}: brim gap {clearance:.2f} < {MIN_INTER_BRIM_GAP_MM}"
                    )
                boxes.append((f"{spec.name}[{idx}]", x0, x1, y0, y1))


def _encode_png(width: int, height: int, rgb_buf: bytearray) -> bytes:
    def _chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    stride = width * 3
    raw_rows = bytearray()
    for y in range(height):
        raw_rows.append(0)
        start = y * stride
        raw_rows.extend(rgb_buf[start : start + stride])

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), level=6)
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")


def _render_plate_png(plate: int, size: int, meshes: dict[str, MeshData], mode: str) -> bytes:
    bg = (240, 244, 248)
    grid_c = (218, 224, 232)
    border_c = (150, 162, 178)
    brim_fill = (206, 220, 232)
    brim_edge = (130, 146, 164)
    buf = bytearray(bg * (size * size))

    def _set_px(px: int, py: int, col: tuple[int, int, int]) -> None:
        if 0 <= px < size and 0 <= py < size:
            idx = (py * size + px) * 3
            buf[idx] = col[0]
            buf[idx + 1] = col[1]
            buf[idx + 2] = col[2]

    def _fill_rect(x0_mm: float, y0_mm: float, x1_mm: float, y1_mm: float, fill, edge) -> None:
        px0 = max(0, min(size - 1, int(round(x0_mm / PLATE_SIZE_MM * (size - 1)))))
        px1 = max(0, min(size - 1, int(round(x1_mm / PLATE_SIZE_MM * (size - 1)))))
        py0 = max(0, min(size - 1, int(round((1.0 - y1_mm / PLATE_SIZE_MM) * (size - 1)))))
        py1 = max(0, min(size - 1, int(round((1.0 - y0_mm / PLATE_SIZE_MM) * (size - 1)))))
        for py in range(py0, py1 + 1):
            is_y_edge = py == py0 or py == py1
            for px in range(px0, px1 + 1):
                _set_px(px, py, edge if (is_y_edge or px == px0 or px == px1) else fill)

    for mm in range(32, 256, 32):
        g = int(round(mm / PLATE_SIZE_MM * (size - 1)))
        for k in range(size):
            _set_px(g, k, grid_c)
            _set_px(k, g, grid_c)
    for k in range(size):
        _set_px(k, 0, border_c)
        _set_px(k, size - 1, border_c)
        _set_px(0, k, border_c)
        _set_px(size - 1, k, border_c)

    for spec in PART_SPECS:
        if spec.plate != plate:
            continue
        btype, bwidth, _ = _brim_params(spec, mode)
        if btype == "no_brim" or bwidth <= 0:
            continue
        mesh = meshes[spec.name]
        for cx, cy in spec.positions:
            _fill_rect(
                cx - mesh.dx / 2.0 - bwidth,
                cy - mesh.dy / 2.0 - bwidth,
                cx + mesh.dx / 2.0 + bwidth,
                cy + mesh.dy / 2.0 + bwidth,
                brim_fill,
                brim_edge,
            )

    for spec in PART_SPECS:
        if spec.plate != plate:
            continue
        mesh = meshes[spec.name]
        fill = EXTRUDER_COLORS[spec.extruder]
        edge = (max(0, fill[0] - 48), max(0, fill[1] - 48), max(0, fill[2] - 48))
        for cx, cy in spec.positions:
            _fill_rect(cx - mesh.dx / 2.0, cy - mesh.dy / 2.0, cx + mesh.dx / 2.0, cy + mesh.dy / 2.0, fill, edge)

    return _encode_png(size, size, buf)


def _object_model_xml(obj_index: int, mesh: MeshData) -> str:
    part_id = 2 * obj_index - 1
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">',
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>',
        " <resources>",
        f'  <object id="{part_id}" p:UUID="{_det_uuid(f"mesh.{obj_index}")}" type="model">',
        "   <mesh>",
        "    <vertices>",
    ]
    lines.extend(f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>' for x, y, z in mesh.vertices)
    lines.append("    </vertices>")
    lines.append("    <triangles>")
    lines.extend(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in mesh.triangles)
    lines.extend(["    </triangles>", "   </mesh>", "  </object>", " </resources>", "</model>", ""])
    return "\n".join(lines)


def _root_model_xml(title: str, meshes: dict[str, MeshData]) -> str:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">',
        f' <metadata name="Application">{APP_VERSION}</metadata>',
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>',
        ' <metadata name="Copyright"></metadata>',
        f' <metadata name="CreationDate">{DEFAULT_DATE}</metadata>',
        ' <metadata name="Description"></metadata>',
        ' <metadata name="Designer">Plopli</metadata>',
        ' <metadata name="DesignerCover"></metadata>',
        ' <metadata name="DesignerUserId"></metadata>',
        ' <metadata name="License">CC BY-NC-SA 4.0</metadata>',
        f' <metadata name="ModificationDate">{DEFAULT_DATE}</metadata>',
        ' <metadata name="Origin"></metadata>',
        ' <metadata name="ProfileCover"></metadata>',
        ' <metadata name="ProfileDescription"></metadata>',
        ' <metadata name="ProfileTitle"></metadata>',
        ' <metadata name="Thumbnail_Middle">/Metadata/plate_1.png</metadata>',
        ' <metadata name="Thumbnail_Small">/Metadata/plate_1_small.png</metadata>',
        f' <metadata name="Title">{title}</metadata>',
        " <resources>",
    ]
    for obj_index in range(1, len(PART_SPECS) + 1):
        wrap_id = 2 * obj_index
        part_id = 2 * obj_index - 1
        lines.extend([
            f'  <object id="{wrap_id}" p:UUID="{_det_uuid(f"wrap.{obj_index}")}" type="model">',
            "   <components>",
            f'    <component p:path="/3D/Objects/object_{obj_index}.model" objectid="{part_id}" p:UUID="{_det_uuid(f"comp.{obj_index}")}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>',
            "   </components>",
            "  </object>",
        ])
    lines.append(" </resources>")
    lines.append(f' <build p:UUID="{_det_uuid("build")}">')
    for obj_index, spec in enumerate(PART_SPECS, start=1):
        wrap_id = 2 * obj_index
        mesh = meshes[spec.name]
        z_center = mesh.dz / 2.0
        x_offset = PLATE2_WORLD_X_OFFSET if spec.plate == 2 else 0.0
        for inst_idx, (cx, cy) in enumerate(spec.positions):
            lines.append(
                f'  <item objectid="{wrap_id}" p:UUID="{_det_uuid(f"item.{obj_index}.{inst_idx}")}" '
                f'transform="1 0 0 0 1 0 0 0 1 {cx + x_offset:.6f} {cy:.6f} {z_center:.6f}" printable="1"/>'
            )
    lines.extend([" </build>", "</model>", ""])
    return "\n".join(lines)


def _model_rels_xml(obj_count: int) -> str:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
    ]
    for idx in range(1, obj_count + 1):
        lines.append(
            f' <Relationship Target="/3D/Objects/object_{idx}.model" Id="rel-{idx}" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        )
    lines.extend(["</Relationships>", ""])
    return "\n".join(lines)


def _model_settings_xml(meshes: dict[str, MeshData], mode: str) -> str:
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', "<config>"]
    for obj_index, spec in enumerate(PART_SPECS, start=1):
        wrap_id = 2 * obj_index
        part_id = 2 * obj_index - 1
        mesh = meshes[spec.name]
        face_count = len(mesh.triangles)
        ox, oy, oz = mesh.dx / 2.0, mesh.dy / 2.0, mesh.dz / 2.0
        btype, bwidth, bgap = _brim_params(spec, mode)

        lines.extend([
            f'  <object id="{wrap_id}">',
            f'    <metadata key="name" value="{spec.name}"/>',
            f'    <metadata key="brim_type" value="{btype}"/>',
            f'    <metadata key="brim_object_gap" value="{bgap:g}"/>',
        ])
        if bwidth > 0:
            lines.append(f'    <metadata key="brim_width" value="{bwidth:g}"/>')
        lines.extend([
            f'    <metadata key="extruder" value="{spec.extruder}"/>',
            f'    <metadata key="wall_loops" value="{spec.wall_loops}"/>',
            f'    <metadata face_count="{face_count}"/>',
            f'    <part id="{part_id}" subtype="normal_part" uuid="{_det_uuid(f"partmeta.{obj_index}")}">',
            f'      <metadata key="name" value="{spec.name}"/>',
            f'      <metadata key="matrix" value="1 0 0 {ox:.6f} 0 1 0 {oy:.6f} 0 0 1 {oz:.6f} 0 0 0 1"/>',
            f'      <metadata key="source_file" value="{spec.stl_stem}.stl"/>',
            '      <metadata key="source_object_id" value="0"/>',
            '      <metadata key="source_volume_id" value="0"/>',
            f'      <metadata key="source_offset_x" value="{ox:.6f}"/>',
            f'      <metadata key="source_offset_y" value="{oy:.6f}"/>',
            f'      <metadata key="source_offset_z" value="{oz:.6f}"/>',
            f'      <mesh_stat face_count="{face_count}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>',
            "    </part>",
            "  </object>",
        ])

    identify_id = 100
    plate_titles = (
        (1, "Plate 1: Dovetail Locks (D1, D2, D3)"),
        (2, "Plate 2: Standoffs &amp; Plugs (Gauge, S1, S2, S3)"),
    )
    for plate_id, plate_name in plate_titles:
        lines.extend([
            "  <plate>",
            f'    <metadata key="plater_id" value="{plate_id}"/>',
            f'    <metadata key="plater_name" value="{plate_name}"/>',
            '    <metadata key="locked" value="false"/>',
            '    <metadata key="filament_map_mode" value="Auto For Flush"/>',
            '    <metadata key="filament_maps" value="1 1"/>',
            '    <metadata key="filament_volume_maps" value="0 0"/>',
            f'    <metadata key="thumbnail_file" value="Metadata/plate_{plate_id}.png"/>',
            f'    <metadata key="thumbnail_no_light_file" value="Metadata/plate_no_light_{plate_id}.png"/>',
            f'    <metadata key="top_file" value="Metadata/top_{plate_id}.png"/>',
            f'    <metadata key="pick_file" value="Metadata/pick_{plate_id}.png"/>',
        ])
        for obj_index, spec in enumerate(PART_SPECS, start=1):
            if spec.plate != plate_id:
                continue
            wrap_id = 2 * obj_index
            for inst_idx in range(len(spec.positions)):
                lines.extend([
                    "    <model_instance>",
                    f'      <metadata key="object_id" value="{wrap_id}"/>',
                    f'      <metadata key="instance_id" value="{inst_idx}"/>',
                    f'      <metadata key="identify_id" value="{identify_id}"/>',
                    "    </model_instance>",
                ])
                identify_id += 1
        lines.append("  </plate>")

    lines.append("  <assemble>")
    for obj_index, spec in enumerate(PART_SPECS, start=1):
        wrap_id = 2 * obj_index
        for inst_idx in range(len(spec.positions)):
            lines.append(
                f'    <assemble_item object_id="{wrap_id}" instance_id="{inst_idx}" '
                'transform="1 0 0 0 1 0 0 0 1 0 0 0" offset="0 0 0"/>'
            )
    lines.extend(["  </assemble>", "</config>", ""])
    return "\n".join(lines)


def _layer_config_ranges_xml() -> str:
    lines = ['<?xml version="1.0" encoding="utf-8"?>', "<objects>"]
    for obj_index, spec in enumerate(PART_SPECS, start=1):
        if spec.slow_pin_z_range is None:
            continue
        z0, z1 = spec.slow_pin_z_range
        lines.extend([
            f' <object id="{obj_index}">',
            f'  <range min_z="{z0:.2f}" max_z="{z1:.2f}">',
            '   <option opt_key="extruder">0</option>',
            '   <option opt_key="inner_wall_speed">20</option>',
            '   <option opt_key="layer_height">0.2</option>',
            '   <option opt_key="outer_wall_speed">15</option>',
            "  </range>",
            " </object>",
        ])
    lines.extend(["</objects>", ""])
    return "\n".join(lines)


def _cut_information_xml(obj_count: int) -> str:
    lines = ['<?xml version="1.0" encoding="utf-8"?>', "<objects>"]
    for idx in range(1, obj_count + 1):
        lines.extend([
            f' <object id="{idx}">',
            '  <cut_id id="0" check_sum="1" connectors_cnt="0"/>',
            " </object>",
        ])
    lines.extend(["</objects>", ""])
    return "\n".join(lines)


def _plate_json(plate_id: int, meshes: dict[str, MeshData]) -> str:
    bbox_objects = []
    all_x0, all_y0, all_x1, all_y1 = [], [], [], []
    filament_ids_set: set[int] = set()
    for obj_index, spec in enumerate(PART_SPECS, start=1):
        if spec.plate != plate_id:
            continue
        wrap_id = 2 * obj_index
        mesh = meshes[spec.name]
        filament_ids_set.add(spec.extruder - 1)
        for cx, cy in spec.positions:
            x0 = round(cx - mesh.dx / 2.0, 5)
            y0 = round(cy - mesh.dy / 2.0, 5)
            x1 = round(cx + mesh.dx / 2.0, 5)
            y1 = round(cy + mesh.dy / 2.0, 5)
            all_x0.append(x0)
            all_y0.append(y0)
            all_x1.append(x1)
            all_y1.append(y1)
            bbox_objects.append({
                "area": round(mesh.dx * mesh.dy, 4),
                "bbox": [x0, y0, x1, y1],
                "id": wrap_id,
                "layer_height": 0.2,
                "name": spec.name,
            })

    filament_ids = sorted(filament_ids_set)
    colors_hex = {0: "#2E86AB", 1: "#F6AE2D"}
    payload = {
        "bbox_all": [min(all_x0), min(all_y0), max(all_x1), max(all_y1)],
        "bbox_objects": bbox_objects,
        "bed_type": "textured_plate",
        "filament_colors": [colors_hex[fid] for fid in filament_ids],
        "filament_ids": filament_ids,
        "first_extruder": filament_ids[0],
        "first_layer_time": 0.0,
        "is_seq_print": False,
        "nozzle_diameter": 0.4,
        "version": 2,
    }
    return json.dumps(payload, separators=(",", ":"))


def _patch_asa_project_settings(raw_bytes: bytes) -> bytes:
    """Apply 2026-12-08 SUNLU ASA baseline overrides to cloned engineering project_settings.config."""
    cfg = json.loads(raw_bytes.decode("utf-8"))
    cfg["filament_type"] = ["ASA", "ASA", "ASA"]
    cfg["filament_vendor"] = ["SUNLU", "SUNLU", "SUNLU"]
    cfg["filament_settings_id"] = [
        "SUNLU ASA - Main Shells",
        "SUNLU ASA - Small Pins",
        "SUNLU ASA - Spare",
    ]
    cfg["nozzle_temperature"] = ["262", "262", "262"]
    cfg["nozzle_temperature_initial_layer"] = ["262", "262", "262"]
    cfg["nozzle_temperature_range_high"] = ["275", "275", "275"]
    cfg["nozzle_temperature_range_low"] = ["240", "240", "240"]
    cfg["textured_plate_temp"] = ["100", "100", "100"]
    cfg["textured_plate_temp_initial_layer"] = ["100", "100", "100"]
    cfg["hot_plate_temp"] = ["100", "100", "100"]
    cfg["hot_plate_temp_initial_layer"] = ["100", "100", "100"]
    if "eng_plate_temp" in cfg:
        cfg["eng_plate_temp"] = ["100", "100", "100"]
    if "eng_plate_temp_initial_layer" in cfg:
        cfg["eng_plate_temp_initial_layer"] = ["100", "100", "100"]
    cfg["auxiliary_fan"] = "0"
    cfg["additional_cooling_fan_speed"] = ["0", "0", "0"]
    cfg["optional_cooling_fan_speed"] = ["0", "0", "0"]
    cfg["fan_min_speed"] = ["10", "10", "10"]
    cfg["fan_max_speed"] = ["10", "20", "10"]
    cfg["overhang_fan_speed"] = ["20", "20", "20"]
    cfg["close_fan_the_first_x_layers"] = ["5", "5", "5"]
    cfg["close_additional_fan_first_x_layers"] = ["5", "5", "5"]
    cfg["filament_max_volumetric_speed"] = ["14", "14", "14"]
    cfg["brim_type"] = "outer_only"
    cfg["brim_width"] = "5"
    cfg["brim_object_gap"] = "0.1"
    cfg["filament_density"] = ["1.07", "1.07", "1.07"]
    return json.dumps(cfg, indent=4).encode("utf-8")


def _estimate_plates(meshes: dict[str, MeshData], mode: str) -> dict[int, dict[str, float | int]]:
    # Effective part density + extrusion speed heuristic for X1C 0.20 mm Arachne mixed wall/infill
    density_g_cm3 = 1.07 if mode == "asa" else 1.24
    eff_vol_rate_mm3_s = 7.8 if mode == "asa" else 9.2
    brim_extra_mm3 = 550.0 if mode == "asa" else 220.0
    stats: dict[int, dict[str, float | int]] = {}
    for plate in (1, 2):
        n_inst = 0
        vol_mm3 = 0.0
        for spec in PART_SPECS:
            if spec.plate != plate:
                continue
            m = meshes[spec.name]
            k = len(spec.positions)
            n_inst += k
            # Solid-equivalent factor (~0.72 average wall+25% gyroid infill across small parts)
            vol_mm3 += k * (m.volume_mm3 * 0.78)
        vol_mm3 += brim_extra_mm3
        mass_g = (vol_mm3 / 1000.0) * density_g_cm3
        est_min = 6.5 + (vol_mm3 / eff_vol_rate_mm3_s) / 60.0 + n_inst * 0.35
        stats[plate] = {
            "instances": n_inst,
            "filament_cm3": round(vol_mm3 / 1000.0, 2),
            "filament_g": round(mass_g, 1),
            "est_minutes": round(est_min, 1),
        }
    return stats


def _build_3mf(
    template_path: Path,
    dest_path: Path,
    title: str,
    mode: str,
    meshes: dict[str, MeshData],
) -> None:
    preserved_files = (
        "[Content_Types].xml",
        "_rels/.rels",
        "Metadata/project_settings.config",
        "Metadata/slice_info.config",
        "Metadata/filament_sequence.json",
    )
    with zipfile.ZipFile(template_path, "r") as zin:
        preserved = {name: zin.read(name) for name in preserved_files}

    if mode == "asa":
        preserved["Metadata/project_settings.config"] = _patch_asa_project_settings(
            preserved["Metadata/project_settings.config"]
        )

    # Clear Plate 2 old TPU filament slot from filament_sequence if needed (both plates use slots 1 & 2)
    preserved["Metadata/filament_sequence.json"] = json.dumps(
        {"plate_1": {"sequence": []}, "plate_2": {"sequence": []}}, separators=(",", ":")
    ).encode("utf-8")

    p1_512 = _render_plate_png(1, 512, meshes, mode)
    p1_128 = _render_plate_png(1, 128, meshes, mode)
    p2_512 = _render_plate_png(2, 512, meshes, mode)
    p2_128 = _render_plate_png(2, 128, meshes, mode)
    thumbs = {
        "Metadata/plate_1.png": p1_512,
        "Metadata/plate_1_small.png": p1_128,
        "Metadata/plate_no_light_1.png": p1_512,
        "Metadata/top_1.png": p1_512,
        "Metadata/pick_1.png": p1_128,
        "Metadata/plate_2.png": p2_512,
        "Metadata/plate_2_small.png": p2_128,
        "Metadata/plate_no_light_2.png": p2_512,
        "Metadata/top_2.png": p2_512,
        "Metadata/pick_2.png": p2_128,
    }

    tmp_path = dest_path.with_suffix(".3mf.tmp")
    with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for name, data in preserved.items():
            zout.writestr(name, data)
        zout.writestr("3D/_rels/3dmodel.model.rels", _model_rels_xml(len(PART_SPECS)))
        zout.writestr("3D/3dmodel.model", _root_model_xml(title, meshes))
        for obj_index, spec in enumerate(PART_SPECS, start=1):
            zout.writestr(
                f"3D/Objects/object_{obj_index}.model",
                _object_model_xml(obj_index, meshes[spec.name]),
            )
        zout.writestr("Metadata/model_settings.config", _model_settings_xml(meshes, mode))
        zout.writestr("Metadata/layer_config_ranges.xml", _layer_config_ranges_xml())
        zout.writestr("Metadata/cut_information.xml", _cut_information_xml(len(PART_SPECS)))
        zout.writestr("Metadata/plate_1.json", _plate_json(1, meshes))
        zout.writestr("Metadata/plate_2.json", _plate_json(2, meshes))
        for name, png_bytes in thumbs.items():
            zout.writestr(name, png_bytes)

    os.replace(tmp_path, dest_path)


def main() -> int:
    proj_dir = Path(__file__).resolve().parent
    meshes = _load_meshes(proj_dir / "stl")

    targets = (
        (
            "pla",
            proj_dir / "Enclosure_Test_Prints_Plate_PLA_Test.3mf",
            proj_dir / "Mechanism_Eval_Plate_PLA_Test.3mf",
            "Mechanism_Eval_Suite (X1C 0.20mm PLA-HW Test)",
        ),
        (
            "asa",
            proj_dir / "Enclosure_Test_Prints_Plate_Engineering_PETG_ASA.3mf",
            proj_dir / "Mechanism_Eval_Plate_Engineering_ASA.3mf",
            "Mechanism_Eval_Suite (X1C 0.20mm SUNLU ASA)",
        ),
    )

    for mode, template_path, dest_path, title in targets:
        _verify_layout(meshes, mode)
        _build_3mf(template_path, dest_path, title, mode, meshes)
        est = _estimate_plates(meshes, mode)
        print(
            f"Built {dest_path.name} ({dest_path.stat().st_size} bytes) | "
            f"Plate 1: {est[1]['instances']} parts, ~{est[1]['filament_g']} g, ~{est[1]['est_minutes']} min | "
            f"Plate 2: {est[2]['instances']} parts, ~{est[2]['filament_g']} g, ~{est[2]['est_minutes']} min"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

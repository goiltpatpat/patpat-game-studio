#!/usr/bin/env python3
"""
Patpat Game Studio — Built-In Procedural Asset, PBR Material, Audio & Character Forge Engine.

Zero-dependency Python 3.11+ stdlib core:
  1. `pbr`     — Toroidal 100% seamless tileable PBR texture baker:
                 albedo.png (sRGB), normal.png (OpenGL +Y Scharr 3x3), roughness.png,
                 ao.png, metalness.png, packed glTF orm.png (R=AO, G=Rough, B=Metal),
                 height.png, optional 2x2 preview.png, and material.json.
  2. `mesh`    — Pure-stdlib spec-compliant binary glTF 2.0 (.glb) generator for
                 articulated stylized 3D characters with baked `Idle`, `Run`, and `Jump`
                 keyframe animations (ground pivot y=0, +Y up / -Z forward) and 3D props.
  3. `sprite`  — Pure-stdlib transparent RGBA 2D stylized chibi/creature sprite-sheet
                 generator (`sheet.png`, `silhouette.png` audit strip, and `atlas.json`
                 with negative-space silhouette coverage metrics).
  4. `sfx`     — Pure-stdlib Transient + Body + Tail 16-bit 44.1kHz PCM `.wav`
                 procedural SFX synthesizer (8 presets + pentatonic pitch variants).
  5. `bpy`     — Parametric Blender Python recipe emitter (isolated authoring tool,
                 preserving the GPL tool vs MIT game-runtime firewall).
  6. `inspect` — Zero-dependency binary .glb integrity, BIN chunk, animation & triangle
                 budget auditor with fail-closed --max-tris gate.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import struct
import subprocess
import sys
import wave
import zlib
from pathlib import Path

MATERIAL_PRESETS = (
    "stone-bricks",
    "brushed-metal",
    "tech-deck",
    "stylized-grass",
    "sandstone",
    "crystal-facet",
)

BIPED_ARCHETYPES = ("stylized-biped", "hero-bot", "armored-knight")

MESH_ARCHETYPES = (
    "stylized-biped",
    "hero-bot",
    "armored-knight",
    "chamfer-platform",
    "crystal-shard",
    "beacon-sentinel",
    "pine-tree",
    "crate",
)

SFX_PRESETS = (
    "jump",
    "dash",
    "land",
    "pickup",
    "hit",
    "explosion",
    "ui-confirm",
    "footstep",
)
SPRITE_ARCHETYPES = ("chibi-knight", "chibi-mage", "chibi-ranger", "moss-slime")
SPRITE_PALETTES = ("autumn", "forest", "starlight", "ember")
TONAL_SFX_PRESETS = {"jump", "pickup", "ui-confirm"}
PENTATONIC_SEMITONES = (0, 2, 4, 7, 9, 12)
SFX_SAMPLE_RATE = 44100


# ---------------------------------------------------------------------------
# Deterministic Hash & Seamless Toroidal Periodic Noise (Zero External Deps)
# ---------------------------------------------------------------------------

def _hash2(ix: int, iy: int, seed: int) -> float:
    h = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h ^= h >> 16
    return h / 4294967296.0


def _smoothstep(t: float) -> float:
    return t * t * (3.0 - 2.0 * t)


def _clamp01(v: float) -> float:
    return 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)


def _periodic_value_noise(u: float, v: float, period: int, seed: int) -> float:
    fx = (u % 1.0) * period
    fy = (v % 1.0) * period
    x0 = int(math.floor(fx)) % period
    y0 = int(math.floor(fy)) % period
    x1 = (x0 + 1) % period
    y1 = (y0 + 1) % period
    tx = _smoothstep(fx - math.floor(fx))
    ty = _smoothstep(fy - math.floor(fy))

    c00 = _hash2(x0, y0, seed)
    c10 = _hash2(x1, y0, seed)
    c01 = _hash2(x0, y1, seed)
    c11 = _hash2(x1, y1, seed)
    nx0 = c00 + (c10 - c00) * tx
    nx1 = c01 + (c11 - c01) * tx
    return nx0 + (nx1 - nx0) * ty


def _periodic_fbm(u: float, v: float, base_period: int, seed: int, octaves: int = 4) -> float:
    total = 0.0
    amp = 0.5
    norm = 0.0
    period = base_period
    for o in range(octaves):
        total += amp * _periodic_value_noise(u, v, period, seed + o * 97)
        norm += amp
        amp *= 0.5
        period *= 2
    return total / norm if norm > 0 else 0.0


def _periodic_worley(u: float, v: float, period: int, seed: int) -> tuple[float, float]:
    fx = (u % 1.0) * period
    fy = (v % 1.0) * period
    cx = int(math.floor(fx))
    cy = int(math.floor(fy))
    d1 = 9.0
    d2 = 9.0
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            gx = (cx + dx) % period
            gy = (cy + dy) % period
            px = cx + dx + _hash2(gx, gy, seed + 11)
            py = cy + dy + _hash2(gx, gy, seed + 37)
            dist = math.hypot(fx - px, fy - py)
            if dist < d1:
                d2 = d1
                d1 = dist
            elif dist < d2:
                d2 = dist
    return min(1.0, d1), min(1.0, d2 - d1)


# ---------------------------------------------------------------------------
# Pure-Stdlib PNG Writer
# ---------------------------------------------------------------------------

def _png_chunk(tag: bytes, payload: bytes) -> bytes:
    crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
    return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)


def _write_png_rgb(path: Path, width: int, height: int, rgb_bytes: bytes) -> None:
    stride = width * 3
    raw = bytearray((stride + 1) * height)
    for y in range(height):
        dst_off = y * (stride + 1)
        raw[dst_off] = 0
        src_off = y * stride
        raw[dst_off + 1 : dst_off + 1 + stride] = rgb_bytes[src_off : src_off + stride]

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    data = b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", idat) + _png_chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _write_png_rgba(path: Path, width: int, height: int, rgba_bytes: bytes) -> None:
    stride = width * 4
    raw = bytearray((stride + 1) * height)
    for y in range(height):
        dst_off = y * (stride + 1)
        raw[dst_off] = 0
        src_off = y * stride
        raw[dst_off + 1 : dst_off + 1 + stride] = rgba_bytes[src_off : src_off + stride]

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    data = b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", idat) + _png_chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


# ---------------------------------------------------------------------------
# PBR Material Baker (Calibrated Dielectric/Metal Ranges + Scharr NormalGL + ORM)
# ---------------------------------------------------------------------------

def _sample_material_pixel(
    preset: str, u: float, v: float, seed: int
) -> tuple[float, tuple[float, float, float], float, float]:
    fbm_macro = _periodic_fbm(u, v, 4, seed, 4)
    fbm_micro = _periodic_fbm(u, v, 16, seed + 503, 3)

    if preset == "stone-bricks":
        rows = 4.0
        cols = 2.0
        ry = math.floor(v * rows)
        u_shift = (u + (0.5 / cols if int(ry) % 2 else 0.0)) % 1.0
        fx = (u_shift * cols) % 1.0
        fy = (v * rows) % 1.0
        mortar = 1.0 if (fx < 0.045 or fx > 0.955 or fy < 0.07 or fy > 0.93) else 0.0
        bevel = min(fx, 1.0 - fx, fy * 0.6, (1.0 - fy) * 0.6)
        bevel_t = _clamp01(bevel / 0.1)
        brick_tint = _hash2(int(math.floor(u_shift * cols)) % 2, int(ry) % 4, seed + 91)
        h = 0.18 + 0.06 * fbm_micro if mortar else 0.48 + 0.34 * bevel_t + 0.15 * fbm_macro + 0.05 * fbm_micro
        base = 0.32 + 0.12 * brick_tint + 0.08 * fbm_macro
        albedo = (0.20, 0.21, 0.23) if mortar else (base * 0.92, base * 0.95, base * 1.02)
        rough = 0.92 if mortar else _clamp01(0.76 + (fbm_micro - 0.5) * 0.18)
        return _clamp01(h), albedo, rough, 0.0

    if preset == "brushed-metal":
        streaks = _periodic_fbm(u * 1.0, v * 8.0, 8, seed + 17, 3)
        panel_seam = 1.0 if (abs((u * 2.0) % 1.0 - 0.5) > 0.485 or abs((v * 2.0) % 1.0 - 0.5) > 0.485) else 0.0
        h = 0.25 if panel_seam else 0.68 + 0.18 * streaks + 0.06 * fbm_micro
        v_col = 0.72 + 0.12 * streaks - 0.22 * panel_seam
        albedo = (v_col * 0.94, v_col * 0.97, min(0.95, v_col * 1.03))
        rough = 0.65 if panel_seam else _clamp01(0.28 + (streaks - 0.5) * 0.18)
        return _clamp01(h), albedo, rough, 0.0 if panel_seam else 0.92

    if preset == "tech-deck":
        gx = (u * 4.0) % 1.0
        gy = (v * 4.0) % 1.0
        groove = 1.0 if (gx < 0.04 or gx > 0.96 or gy < 0.04 or gy > 0.96) else 0.0
        stud = 1.0 if (abs(gx - 0.14) < 0.04 and abs(gy - 0.14) < 0.04) else 0.0
        h = 0.16 if groove else (0.86 if stud else 0.62 + 0.14 * fbm_macro + 0.06 * fbm_micro)
        if groove:
            albedo = (0.14, 0.18, 0.24)
            rough = 0.88
            metal = 0.1
        elif stud:
            albedo = (0.45, 0.54, 0.64)
            rough = 0.34
            metal = 0.85
        else:
            b = 0.22 + 0.07 * fbm_macro
            albedo = (b * 0.86, b * 0.98, b * 1.18)
            rough = _clamp01(0.68 + (fbm_micro - 0.5) * 0.16)
            metal = 0.22
        return _clamp01(h), albedo, rough, metal

    if preset == "stylized-grass":
        d1, edge = _periodic_worley(u, v, 8, seed + 23)
        blades = _periodic_fbm(u * 2.0, v * 2.0, 12, seed + 71, 3)
        h = 0.35 + 0.35 * blades + 0.22 * (1.0 - d1)
        g_luma = 0.34 + 0.18 * fbm_macro + 0.08 * edge
        albedo = (g_luma * 0.56, min(0.86, g_luma * 1.15), g_luma * 0.48)
        rough = _clamp01(0.82 + (fbm_micro - 0.5) * 0.14)
        return _clamp01(h), albedo, rough, 0.0

    if preset == "sandstone":
        strata = 0.5 + 0.5 * math.sin((v * 6.0 + fbm_macro * 1.4) * math.tau)
        h = 0.35 + 0.36 * strata + 0.20 * fbm_macro + 0.09 * fbm_micro
        warm = 0.52 + 0.16 * strata + 0.08 * fbm_macro
        albedo = (min(0.88, warm * 1.12), warm * 0.88, warm * 0.62)
        rough = _clamp01(0.80 + (fbm_micro - 0.5) * 0.16)
        return _clamp01(h), albedo, rough, 0.0

    d1, edge = _periodic_worley(u, v, 6, seed + 131)
    ridge = _clamp01(1.0 - edge * 2.2)
    h = 0.30 + 0.55 * (1.0 - d1) + 0.15 * fbm_micro
    albedo = (
        _clamp01(0.28 + 0.32 * ridge + 0.12 * fbm_macro),
        _clamp01(0.58 + 0.24 * (1.0 - d1)),
        _clamp01(0.82 + 0.12 * ridge),
    )
    rough = _clamp01(0.18 + 0.16 * d1 + (fbm_micro - 0.5) * 0.08)
    return _clamp01(h), albedo, rough, 0.25


def forge_pbr_pack(
    preset: str,
    out_dir: Path,
    size: int = 256,
    seed: int = 1337,
    normal_strength: float = 2.6,
    write_preview: bool = True,
    project_root: Path | None = None,
) -> dict:
    if preset not in MATERIAL_PRESETS:
        raise ValueError(f"Unknown material preset '{preset}'. Valid: {', '.join(MATERIAL_PRESETS)}")
    if size < 16 or size > 2048 or (size & (size - 1)) != 0:
        raise ValueError(f"Texture size must be a power of two between 16 and 2048, got {size}")

    n = size * size
    heights = [0.0] * n
    albedos = bytearray(n * 3)
    rough_vals = [0.5] * n
    metal_vals = [0.0] * n

    for y in range(size):
        v = y / size
        row_off = y * size
        for x in range(size):
            u = x / size
            h, (r, g, b), rough, metal = _sample_material_pixel(preset, u, v, seed)
            idx = row_off + x
            heights[idx] = h
            rough_vals[idx] = rough
            metal_vals[idx] = metal
            p3 = idx * 3
            albedos[p3] = int(_clamp01(r) * 255.0 + 0.5)
            albedos[p3 + 1] = int(_clamp01(g) * 255.0 + 0.5)
            albedos[p3 + 2] = int(_clamp01(b) * 255.0 + 0.5)

    normals = bytearray(n * 3)
    ao_rgb = bytearray(n * 3)
    rough_rgb = bytearray(n * 3)
    metal_rgb = bytearray(n * 3)
    orm_rgb = bytearray(n * 3)
    height_rgb = bytearray(n * 3)

    for y in range(size):
        ym = (y - 1) % size
        yp = (y + 1) % size
        ym2 = (y - 2) % size
        yp2 = (y + 2) % size
        for x in range(size):
            xm = (x - 1) % size
            xp = (x + 1) % size
            xm2 = (x - 2) % size
            xp2 = (x + 2) % size

            idx = y * size + x
            hc = heights[idx]
            h00 = heights[ym * size + xm]
            h10 = heights[ym * size + x]
            h20 = heights[ym * size + xp]
            h01 = heights[y * size + xm]
            h21 = heights[y * size + xp]
            h02 = heights[yp * size + xm]
            h12 = heights[yp * size + x]
            h22 = heights[yp * size + xp]

            gx = (-3.0 * h00 + 3.0 * h20 - 10.0 * h01 + 10.0 * h21 - 3.0 * h02 + 3.0 * h22) / 32.0
            gy = (3.0 * h00 + 10.0 * h10 + 3.0 * h20 - 3.0 * h02 - 10.0 * h12 - 3.0 * h22) / 32.0
            nx = -gx * normal_strength
            ny = -gy * normal_strength
            nz = 1.0
            inv_len = 1.0 / math.sqrt(nx * nx + ny * ny + nz * nz)
            nx *= inv_len
            ny *= inv_len
            nz *= inv_len

            avg_ring = (
                h00 + h10 + h20 + h01 + h21 + h02 + h12 + h22
                + heights[ym2 * size + x] + heights[yp2 * size + x]
                + heights[y * size + xm2] + heights[y * size + xp2]
            ) / 12.0
            ao = _clamp01(1.0 - max(0.0, avg_ring - hc) * 3.2)
            r_byte = int(_clamp01(rough_vals[idx]) * 255.0 + 0.5)
            m_byte = int(_clamp01(metal_vals[idx]) * 255.0 + 0.5)
            ao_byte = int(ao * 255.0 + 0.5)
            h_byte = int(hc * 255.0 + 0.5)

            p3 = idx * 3
            normals[p3] = int(_clamp01(nx * 0.5 + 0.5) * 255.0 + 0.5)
            normals[p3 + 1] = int(_clamp01(ny * 0.5 + 0.5) * 255.0 + 0.5)
            normals[p3 + 2] = int(_clamp01(nz * 0.5 + 0.5) * 255.0 + 0.5)

            ao_rgb[p3] = ao_rgb[p3 + 1] = ao_rgb[p3 + 2] = ao_byte
            rough_rgb[p3] = rough_rgb[p3 + 1] = rough_rgb[p3 + 2] = r_byte
            metal_rgb[p3] = metal_rgb[p3 + 1] = metal_rgb[p3 + 2] = m_byte
            height_rgb[p3] = height_rgb[p3 + 1] = height_rgb[p3 + 2] = h_byte
            orm_rgb[p3] = ao_byte
            orm_rgb[p3 + 1] = r_byte
            orm_rgb[p3 + 2] = m_byte

    proj = (project_root or out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    _write_png_rgb(_resolve_out(proj, str(out_dir / "albedo.png")), size, size, bytes(albedos))
    _write_png_rgb(_resolve_out(proj, str(out_dir / "normal.png")), size, size, bytes(normals))
    _write_png_rgb(_resolve_out(proj, str(out_dir / "roughness.png")), size, size, bytes(rough_rgb))
    _write_png_rgb(_resolve_out(proj, str(out_dir / "ao.png")), size, size, bytes(ao_rgb))
    _write_png_rgb(_resolve_out(proj, str(out_dir / "metalness.png")), size, size, bytes(metal_rgb))
    _write_png_rgb(_resolve_out(proj, str(out_dir / "orm.png")), size, size, bytes(orm_rgb))
    _write_png_rgb(_resolve_out(proj, str(out_dir / "height.png")), size, size, bytes(height_rgb))

    files = {
        "albedo": "albedo.png",
        "normal_gl": "normal.png",
        "roughness": "roughness.png",
        "ao": "ao.png",
        "metalness": "metalness.png",
        "orm": "orm.png",
        "height": "height.png",
    }

    if write_preview:
        pw, ph = size * 2, size * 2
        sheet = bytearray(pw * ph * 3)
        quads = ((albedos, 0, 0), (normals, size, 0), (orm_rgb, 0, size), (height_rgb, size, size))
        for buf, ox, oy in quads:
            for y in range(size):
                src_off = y * size * 3
                dst_off = ((oy + y) * pw + ox) * 3
                sheet[dst_off : dst_off + size * 3] = buf[src_off : src_off + size * 3]
        _write_png_rgb(_resolve_out(proj, str(out_dir / "preview.png")), pw, ph, bytes(sheet))
        files["preview"] = "preview.png"

    meta = {
        "schema_version": 1,
        "preset": preset,
        "seed": seed,
        "size": size,
        "seamless_toroidal": True,
        "normal_convention": "OpenGL (+Y up)",
        "orm_channels": {"R": "ao", "G": "roughness", "B": "metalness"},
        "license": "Original-Procedural",
        "files": files,
    }
    _resolve_out(proj, str(out_dir / "material.json")).write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta


# ---------------------------------------------------------------------------
# Pure-Stdlib Binary glTF 2.0 (.glb) Character & Prop Forge (+ Baked Animations)
# ---------------------------------------------------------------------------

def _quat_xyz(rx: float, ry: float, rz: float) -> tuple[float, float, float, float]:
    """Intrinsic XYZ Euler -> unit quaternion in glTF [x, y, z, w] order."""
    cx, sx = math.cos(rx * 0.5), math.sin(rx * 0.5)
    cy, sy = math.cos(ry * 0.5), math.sin(ry * 0.5)
    cz, sz = math.cos(rz * 0.5), math.sin(rz * 0.5)
    x = sx * cy * cz + cx * sy * sz
    y = cx * sy * cz - sx * cy * sz
    z = cx * cy * sz + sx * sy * cz
    w = cx * cy * cz - sx * sy * sz
    ln = math.sqrt(x * x + y * y + z * z + w * w) or 1.0
    return (x / ln, y / ln, z / ln, w / ln)


def _ensure_shortest_arc(quats: list[tuple[float, float, float, float]]) -> list[tuple[float, float, float, float]]:
    if not quats:
        return []
    out = [quats[0]]
    for q in quats[1:]:
        prev = out[-1]
        dot = prev[0] * q[0] + prev[1] * q[1] + prev[2] * q[2] + prev[3] * q[3]
        out.append((-q[0], -q[1], -q[2], -q[3]) if dot < 0.0 else q)
    return out


def _box_mesh(
    sx: float,
    sy: float,
    sz: float,
    color: tuple[float, float, float],
    offset: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> tuple[list[tuple[float, float, float]], list[tuple[float, float, float]], list[tuple[float, float]], list[tuple[float, float, float]], list[int]]:
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    ox, oy, oz = offset
    faces = [
        ((0, 0, 1), [(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]),
        ((0, 0, -1), [(hx, -hy, -hz), (-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz)]),
        ((1, 0, 0), [(hx, -hy, hz), (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz)]),
        ((-1, 0, 0), [(-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz)]),
        ((0, 1, 0), [(-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz)]),
        ((0, -1, 0), [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)]),
    ]
    pos: list[tuple[float, float, float]] = []
    nrm: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    cols: list[tuple[float, float, float]] = []
    idx: list[int] = []
    quad_uv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for normal, verts in faces:
        base = len(pos)
        for v, uv in zip(verts, quad_uv):
            pos.append((v[0] + ox, v[1] + oy, v[2] + oz))
            nrm.append((float(normal[0]), float(normal[1]), float(normal[2])))
            uvs.append(uv)
            cols.append(color)
        idx.extend((base, base + 1, base + 2, base, base + 2, base + 3))
    return pos, nrm, uvs, cols, idx


def _octa_mesh(
    rx: float,
    ry: float,
    rz: float,
    color: tuple[float, float, float],
    offset: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> tuple[list[tuple[float, float, float]], list[tuple[float, float, float]], list[tuple[float, float]], list[tuple[float, float, float]], list[int]]:
    ox, oy, oz = offset
    top = (ox, oy + ry, oz)
    bot = (ox, oy - ry, oz)
    ring = [(ox + rx, oy, oz), (ox, oy, oz + rz), (ox - rx, oy, oz), (ox, oy, oz - rz)]
    tris = []
    for i in range(4):
        a, b = ring[i], ring[(i + 1) % 4]
        tris.append((top, b, a))
        tris.append((bot, a, b))
    pos, nrm, uvs, cols, idx = [], [], [], [], []
    for a, b, c in tris:
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        n = (nx / ln, ny / ln, nz / ln)
        base = len(pos)
        for p, uv in ((a, (0.5, 1.0)), (b, (0.0, 0.0)), (c, (1.0, 0.0))):
            pos.append(p)
            nrm.append(n)
            uvs.append(uv)
            cols.append(color)
        idx.extend((base, base + 1, base + 2))
    return pos, nrm, uvs, cols, idx


def _build_archetype_nodes(archetype: str, seed: int) -> tuple[list[dict], list[tuple]]:
    accent_hue = _hash2(seed, 7, 13)
    primary = (0.22 + 0.16 * accent_hue, 0.68, 0.92)
    secondary = (0.52, 0.34 + 0.15 * accent_hue, 0.88)
    dark_trim = (0.16, 0.21, 0.29)
    visor = (0.96, 0.84, 0.28)
    hazard = (0.92, 0.26, 0.42)

    nodes: list[dict] = []
    geoms: list[tuple] = []

    def add_node(
        name: str,
        translation: tuple[float, float, float],
        geom: tuple | None = None,
        children: list[int] | None = None,
        roughness: float = 0.42,
        metallic: float = 0.25,
    ) -> int:
        mesh_idx = None
        if geom is not None:
            mesh_idx = len(geoms)
            geoms.append((geom, roughness, metallic))
        nid = len(nodes)
        node: dict = {"name": name, "translation": [round(c, 5) for c in translation]}
        if mesh_idx is not None:
            node["mesh"] = mesh_idx
        if children:
            node["children"] = children
        nodes.append(node)
        return nid

    if archetype in BIPED_ARCHETYPES:
        armor = archetype == "armored-knight"
        torso_w = 0.62 if armor else 0.50
        metal = 0.72 if armor else 0.32
        rough = 0.32 if armor else 0.44
        boot_l = add_node("Foot.L", (0.0, -0.34, -0.04), _box_mesh(0.18, 0.12, 0.28, dark_trim, (0, 0.06, 0)), roughness=0.65, metallic=0.2)
        shin_l = add_node("Shin.L", (0.0, -0.32, 0.0), _box_mesh(0.16, 0.34, 0.16, secondary, (0, -0.17, 0)), [boot_l], rough, metal)
        thigh_l = add_node("Thigh.L", (-0.15, -0.02, 0.0), _box_mesh(0.18, 0.34, 0.18, dark_trim, (0, -0.17, 0)), [shin_l], 0.55, 0.2)

        boot_r = add_node("Foot.R", (0.0, -0.34, -0.04), _box_mesh(0.18, 0.12, 0.28, dark_trim, (0, 0.06, 0)), roughness=0.65, metallic=0.2)
        shin_r = add_node("Shin.R", (0.0, -0.32, 0.0), _box_mesh(0.16, 0.34, 0.16, secondary, (0, -0.17, 0)), [boot_r], rough, metal)
        thigh_r = add_node("Thigh.R", (0.15, -0.02, 0.0), _box_mesh(0.18, 0.34, 0.18, dark_trim, (0, -0.17, 0)), [shin_r], 0.55, 0.2)

        hand_l = add_node("Hand.L", (0.0, -0.28, 0.0), _box_mesh(0.13, 0.14, 0.14, dark_trim, (0, -0.07, 0)), roughness=0.5, metallic=0.3)
        arm_l = add_node("UpperArm.L", (-(torso_w * 0.5 + 0.11), 0.18, 0.0), _box_mesh(0.16, 0.32, 0.16, primary, (0, -0.14, 0)), [hand_l], rough, metal)

        hand_r = add_node("Hand.R", (0.0, -0.28, 0.0), _box_mesh(0.13, 0.14, 0.14, dark_trim, (0, -0.07, 0)), roughness=0.5, metallic=0.3)
        arm_r = add_node("UpperArm.R", (torso_w * 0.5 + 0.11, 0.18, 0.0), _box_mesh(0.16, 0.32, 0.16, primary, (0, -0.14, 0)), [hand_r], rough, metal)

        crest = add_node("Crest", (0.0, 0.24, -0.02), _octa_mesh(0.14, 0.18, 0.14, secondary), roughness=0.25, metallic=0.4)
        visor_n = add_node("Visor", (0.0, 0.03, -0.19), _box_mesh(0.32, 0.10, 0.08, visor), roughness=0.18, metallic=0.1)
        head = add_node("Head", (0.0, 0.34, 0.0), _box_mesh(0.38, 0.36, 0.36, primary), [visor_n, crest], rough, metal)
        pack = add_node("Backpack", (0.0, 0.06, 0.22), _box_mesh(0.32, 0.34, 0.16, dark_trim), roughness=0.5, metallic=0.4)
        chest = add_node("Chest", (0.0, 0.26, 0.0), _box_mesh(torso_w, 0.44, 0.32, primary), [head, pack, arm_l, arm_r], rough, metal)
        hips = add_node("Hips", (0.0, 0.68, 0.0), _box_mesh(0.42, 0.18, 0.26, dark_trim), [chest, thigh_l, thigh_r], 0.55, 0.25)
        add_node("Root", (0.0, 0.0, 0.0), None, [hips])
    elif archetype == "chamfer-platform":
        cap = add_node("TopCap", (0.0, 0.50, 0.0), _box_mesh(3.2, 0.12, 2.2, (0.34, 0.41, 0.52)), roughness=0.48, metallic=0.28)
        body = add_node("CoreBlock", (0.0, 0.44, 0.0), _box_mesh(3.0, 0.88, 2.0, dark_trim), [cap], roughness=0.72, metallic=0.18)
        add_node("Root", (0.0, 0.0, 0.0), None, [body])
    elif archetype == "crystal-shard":
        inner = add_node("CrystalCore", (0.0, 0.65, 0.0), _octa_mesh(0.42, 0.65, 0.42, visor), roughness=0.18, metallic=0.55)
        ring = add_node("Halo", (0.0, 0.65, 0.0), _box_mesh(0.68, 0.06, 0.68, primary), roughness=0.28, metallic=0.6)
        add_node("Root", (0.0, 0.0, 0.0), None, [inner, ring])
    elif archetype == "beacon-sentinel":
        head = add_node("HazardCore", (0.0, 0.75, 0.0), _octa_mesh(0.45, 0.45, 0.45, hazard), roughness=0.25, metallic=0.4)
        base = add_node("PylonBase", (0.0, 0.45, 0.0), _box_mesh(0.7, 0.9, 0.7, dark_trim), [head], roughness=0.62, metallic=0.3)
        add_node("Root", (0.0, 0.0, 0.0), None, [base])
    elif archetype == "pine-tree":
        top = add_node("CanopyTop", (0.0, 0.80, 0.0), _octa_mesh(0.62, 0.75, 0.62, (0.20, 0.56, 0.34)), roughness=0.82, metallic=0.0)
        mid = add_node("CanopyMid", (0.0, 0.95, 0.0), _octa_mesh(0.92, 0.85, 0.92, (0.16, 0.48, 0.29)), [top], roughness=0.85, metallic=0.0)
        trunk = add_node("Trunk", (0.0, 0.45, 0.0), _box_mesh(0.32, 0.90, 0.32, (0.38, 0.25, 0.16)), [mid], roughness=0.88, metallic=0.0)
        add_node("Root", (0.0, 0.0, 0.0), None, [trunk])
    else:
        trim = add_node("Reinforcement", (0.0, 0.0, 0.0), _box_mesh(1.04, 0.18, 1.04, dark_trim), roughness=0.45, metallic=0.55)
        box = add_node("CrateBody", (0.0, 0.48, 0.0), _box_mesh(0.96, 0.96, 0.96, (0.58, 0.41, 0.24)), [trim], roughness=0.78, metallic=0.05)
        add_node("Root", (0.0, 0.0, 0.0), None, [box])

    return nodes, geoms


def _build_archetype_animations(archetype: str, nodes: list[dict]) -> list[dict]:
    """Build Idle, Run, and Jump keyframe tracks for biped archetypes."""
    if archetype not in BIPED_ARCHETYPES:
        return []
    by_name = {n["name"]: i for i, n in enumerate(nodes)}
    hips_y = float(nodes[by_name["Hips"]]["translation"][1])
    w = 0.85 if archetype == "armored-knight" else 1.0

    # 1. Idle (1.6s seamless loop)
    idle_t = [round(k * 0.2, 4) for k in range(9)]
    idle_u = [k / 8.0 for k in range(9)]
    idle_s = [math.sin(math.tau * u) for u in idle_u]
    idle_tracks = [
        (by_name["Hips"], "translation", [(0.0, hips_y + 0.018 * s, 0.0) for s in idle_s]),
        (by_name["Hips"], "rotation", _ensure_shortest_arc([_quat_xyz(0.0, 0.03 * s, 0.0) for s in idle_s])),
        (by_name["Chest"], "rotation", _ensure_shortest_arc([_quat_xyz(-0.025 + 0.035 * s, 0.0, 0.0) for s in idle_s])),
        (by_name["Head"], "rotation", _ensure_shortest_arc([_quat_xyz(-0.02 * s, 0.06 * s, 0.0) for s in idle_s])),
        (by_name["UpperArm.L"], "rotation", _ensure_shortest_arc([_quat_xyz(0.05 * s, 0.0, -0.06) for s in idle_s])),
        (by_name["UpperArm.R"], "rotation", _ensure_shortest_arc([_quat_xyz(-0.05 * s, 0.0, 0.06) for s in idle_s])),
        (by_name["Thigh.L"], "rotation", _ensure_shortest_arc([_quat_xyz(0.02 * s, 0.0, 0.0) for s in idle_s])),
        (by_name["Thigh.R"], "rotation", _ensure_shortest_arc([_quat_xyz(-0.02 * s, 0.0, 0.0) for s in idle_s])),
    ]

    # 2. Run (0.64s seamless loop with knee flexion & opposite arm/leg counter-swing)
    run_t = [round(k * 0.08, 4) for k in range(9)]
    run_u = [k / 8.0 for k in range(9)]
    run_s = [math.sin(math.tau * u) for u in run_u]
    run_b = [abs(s) for s in run_s]
    run_tracks = [
        (by_name["Hips"], "translation", [(0.0, hips_y - 0.025 + 0.055 * b, 0.0) for b in run_b]),
        (by_name["Hips"], "rotation", _ensure_shortest_arc([_quat_xyz(0.0, 0.14 * w * s, 0.0) for s in run_s])),
        (by_name["Chest"], "rotation", _ensure_shortest_arc([_quat_xyz(-0.22 * w - 0.04 * b, -0.18 * w * s, 0.0) for s, b in zip(run_s, run_b)])),
        (by_name["Head"], "rotation", _ensure_shortest_arc([_quat_xyz(0.14 * w, 0.04 * s, 0.0) for s in run_s])),
        (by_name["Thigh.L"], "rotation", _ensure_shortest_arc([_quat_xyz(0.78 * w * s, 0.0, 0.0) for s in run_s])),
        (by_name["Thigh.R"], "rotation", _ensure_shortest_arc([_quat_xyz(-0.78 * w * s, 0.0, 0.0) for s in run_s])),
        (by_name["Shin.L"], "rotation", _ensure_shortest_arc([_quat_xyz(-0.12 - 0.72 * w * max(0.0, math.cos(math.tau * u - 0.35)), 0.0, 0.0) for u in run_u])),
        (by_name["Shin.R"], "rotation", _ensure_shortest_arc([_quat_xyz(-0.12 - 0.72 * w * max(0.0, math.cos(math.tau * (u + 0.5) - 0.35)), 0.0, 0.0) for u in run_u])),
        (by_name["UpperArm.L"], "rotation", _ensure_shortest_arc([_quat_xyz(-0.72 * w * s, 0.0, -0.08) for s in run_s])),
        (by_name["UpperArm.R"], "rotation", _ensure_shortest_arc([_quat_xyz(0.72 * w * s, 0.0, 0.08) for s in run_s])),
    ]

    # 3. Jump (0.80s 5-beat arc: Neutral -> Anticipation -> Apex Tuck -> Reach -> Soft Land)
    jump_t = [0.0, 0.12, 0.36, 0.62, 0.80]
    jump_tracks = [
        (by_name["Hips"], "translation", [(0.0, hips_y + dy, 0.0) for dy in (0.0, -0.14, 0.16, 0.06, 0.0)]),
        (by_name["Chest"], "rotation", _ensure_shortest_arc([_quat_xyz(rx * w, 0.0, 0.0) for rx in (0.0, -0.26, -0.14, -0.08, 0.0)])),
        (by_name["Thigh.L"], "rotation", _ensure_shortest_arc([_quat_xyz(rx * w, 0.0, 0.0) for rx in (0.0, 0.42, 0.85, 0.28, 0.0)])),
        (by_name["Thigh.R"], "rotation", _ensure_shortest_arc([_quat_xyz(rx * w, 0.0, 0.0) for rx in (0.0, 0.42, 0.35, -0.15, 0.0)])),
        (by_name["Shin.L"], "rotation", _ensure_shortest_arc([_quat_xyz(rx * w, 0.0, 0.0) for rx in (0.0, -0.75, -1.05, -0.35, 0.0)])),
        (by_name["Shin.R"], "rotation", _ensure_shortest_arc([_quat_xyz(rx * w, 0.0, 0.0) for rx in (0.0, -0.75, -0.65, -0.20, 0.0)])),
        (by_name["UpperArm.L"], "rotation", _ensure_shortest_arc([_quat_xyz(rx * w, 0.0, rz) for rx, rz in ((0.0, -0.06), (-0.55, -0.10), (0.95, -0.22), (0.45, -0.14), (0.0, -0.06))])),
        (by_name["UpperArm.R"], "rotation", _ensure_shortest_arc([_quat_xyz(rx * w, 0.0, rz) for rx, rz in ((0.0, 0.06), (-0.55, 0.10), (0.80, 0.22), (0.35, 0.14), (0.0, 0.06))])),
    ]

    return [
        {"name": "Idle", "times": idle_t, "tracks": idle_tracks},
        {"name": "Run", "times": run_t, "tracks": run_tracks},
        {"name": "Jump", "times": jump_t, "tracks": jump_tracks},
    ]


def forge_glb_mesh(archetype: str, out_path: Path, seed: int = 1337, include_animations: bool = True) -> dict:
    if archetype not in MESH_ARCHETYPES:
        raise ValueError(f"Unknown archetype '{archetype}'. Valid: {', '.join(MESH_ARCHETYPES)}")

    nodes, geoms = _build_archetype_nodes(archetype, seed)
    root_idx = len(nodes) - 1

    bin_blob = bytearray()
    buffer_views: list[dict] = []
    accessors: list[dict] = []
    meshes: list[dict] = []
    materials: list[dict] = []

    def append_chunk(raw: bytes, target: int | None = None) -> int:
        while len(bin_blob) % 4 != 0:
            bin_blob.append(0)
        offset = len(bin_blob)
        bin_blob.extend(raw)
        bv: dict = {"buffer": 0, "byteOffset": offset, "byteLength": len(raw)}
        if target is not None:
            bv["target"] = target
        bv_idx = len(buffer_views)
        buffer_views.append(bv)
        return bv_idx

    total_tris = 0
    for geom, roughness, metallic in geoms:
        pos, nrm, uvs, cols, idx = geom
        total_tris += len(idx) // 3

        pos_bytes = b"".join(struct.pack("<3f", *p) for p in pos)
        nrm_bytes = b"".join(struct.pack("<3f", *n) for n in nrm)
        uv_bytes = b"".join(struct.pack("<2f", *u) for u in uvs)
        col_bytes = b"".join(struct.pack("<3f", *c) for c in cols)
        idx_bytes = b"".join(struct.pack("<H", i) for i in idx)

        min_p = [min(p[k] for p in pos) for k in range(3)]
        max_p = [max(p[k] for p in pos) for k in range(3)]

        bv_pos = append_chunk(pos_bytes, 34962)
        bv_nrm = append_chunk(nrm_bytes, 34962)
        bv_uv = append_chunk(uv_bytes, 34962)
        bv_col = append_chunk(col_bytes, 34962)
        bv_idx = append_chunk(idx_bytes, 34963)

        acc_pos = len(accessors)
        accessors.append({"bufferView": bv_pos, "componentType": 5126, "count": len(pos), "type": "VEC3", "min": min_p, "max": max_p})
        acc_nrm = len(accessors)
        accessors.append({"bufferView": bv_nrm, "componentType": 5126, "count": len(nrm), "type": "VEC3"})
        acc_uv = len(accessors)
        accessors.append({"bufferView": bv_uv, "componentType": 5126, "count": len(uvs), "type": "VEC2"})
        acc_col = len(accessors)
        accessors.append({"bufferView": bv_col, "componentType": 5126, "count": len(cols), "type": "VEC3"})
        acc_idx = len(accessors)
        accessors.append({"bufferView": bv_idx, "componentType": 5123, "count": len(idx), "type": "SCALAR"})

        mat_idx = len(materials)
        materials.append(
            {
                "name": f"mat_{mat_idx}",
                "pbrMetallicRoughness": {
                    "baseColorFactor": [1.0, 1.0, 1.0, 1.0],
                    "metallicFactor": round(metallic, 3),
                    "roughnessFactor": round(roughness, 3),
                },
            }
        )
        meshes.append(
            {
                "primitives": [
                    {
                        "attributes": {
                            "POSITION": acc_pos,
                            "NORMAL": acc_nrm,
                            "TEXCOORD_0": acc_uv,
                            "COLOR_0": acc_col,
                        },
                        "indices": acc_idx,
                        "material": mat_idx,
                    }
                ]
            }
        )

    # Bake glTF 2.0 keyframe animations (bufferViews MUST omit `target` per spec §3.6.2.1)
    gltf_animations: list[dict] = []
    if include_animations:
        for clip in _build_archetype_animations(archetype, nodes):
            times = clip["times"]
            t_bytes = b"".join(struct.pack("<f", float(t)) for t in times)
            bv_t = append_chunk(t_bytes, None)
            acc_t = len(accessors)
            accessors.append(
                {
                    "bufferView": bv_t,
                    "componentType": 5126,
                    "count": len(times),
                    "type": "SCALAR",
                    "min": [float(times[0])],
                    "max": [float(times[-1])],
                }
            )
            samplers: list[dict] = []
            channels: list[dict] = []
            for node_id, path_name, values in clip["tracks"]:
                if path_name == "translation":
                    v_bytes = b"".join(struct.pack("<3f", *v) for v in values)
                    v_type = "VEC3"
                else:
                    v_bytes = b"".join(struct.pack("<4f", *v) for v in values)
                    v_type = "VEC4"
                bv_v = append_chunk(v_bytes, None)
                acc_v = len(accessors)
                accessors.append(
                    {
                        "bufferView": bv_v,
                        "componentType": 5126,
                        "count": len(values),
                        "type": v_type,
                    }
                )
                s_idx = len(samplers)
                samplers.append({"input": acc_t, "interpolation": "LINEAR", "output": acc_v})
                channels.append({"sampler": s_idx, "target": {"node": node_id, "path": path_name}})
            gltf_animations.append({"name": clip["name"], "channels": channels, "samplers": samplers})

    while len(bin_blob) % 4 != 0:
        bin_blob.append(0)

    gltf_doc: dict = {
        "asset": {"version": "2.0", "generator": "Patpat Game Studio Asset Forge v2.2"},
        "scene": 0,
        "scenes": [{"nodes": [root_idx]}],
        "nodes": nodes,
        "meshes": meshes,
        "materials": materials,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(bin_blob)}],
    }
    if gltf_animations:
        gltf_doc["animations"] = gltf_animations

    json_bytes = json.dumps(gltf_doc, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    glb = (
        struct.pack("<4sII", b"glTF", 2, total_len)
        + struct.pack("<I4s", len(json_bytes), b"JSON")
        + json_bytes
        + struct.pack("<I4s", len(bin_blob), b"BIN\x00")
        + bytes(bin_blob)
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(glb)
    return {
        "path": str(out_path),
        "archetype": archetype,
        "seed": seed,
        "nodes": len(nodes),
        "meshes": len(meshes),
        "animations": len(gltf_animations),
        "animation_names": [a["name"] for a in gltf_animations],
        "triangles": total_tris,
        "bytes": len(glb),
        "license": "Original-Procedural",
    }


# ---------------------------------------------------------------------------
# Pure-Stdlib Transient + Body + Tail 16-bit PCM .wav Procedural SFX Forge
# ---------------------------------------------------------------------------

class _SfxRng:
    """Deterministic Mulberry32 PRNG for cross-platform bit-identical WAV synthesis."""

    def __init__(self, seed: int) -> None:
        self.state = seed & 0xFFFFFFFF

    def next(self) -> float:
        self.state = (self.state + 0x6D2B79F5) & 0xFFFFFFFF
        t = ((self.state ^ (self.state >> 15)) * (1 | self.state)) & 0xFFFFFFFF
        t = (t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF)) ^ t
        t &= 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

    def signed(self) -> float:
        return self.next() * 2.0 - 1.0


def _osc_tri(phase: float) -> float:
    t = (phase / math.tau) % 1.0
    return 4.0 * t - 1.0 if t < 0.5 else 3.0 - 4.0 * t


def _osc_saw(phase: float) -> float:
    return 2.0 * ((phase / math.tau) % 1.0) - 1.0


def _synthesize_sfx_samples(preset: str, seed: int, variant: int = 0) -> list[float]:
    if preset not in SFX_PRESETS:
        raise ValueError(f"Unknown SFX preset '{preset}'. Valid: {', '.join(SFX_PRESETS)}")
    sr = SFX_SAMPLE_RATE
    rng = _SfxRng((seed * 7919 + variant * 104729 + sum(ord(c) for c in preset) * 31) & 0xFFFFFFFF)

    if preset in TONAL_SFX_PRESETS:
        semis = PENTATONIC_SEMITONES[variant % len(PENTATONIC_SEMITONES)]
        pitch = (2.0 ** (semis / 12.0)) * (1.0 + rng.signed() * 0.008)
    else:
        pitch = 0.88 + rng.next() * 0.26

    durations = {
        "jump": 0.19,
        "dash": 0.25,
        "land": 0.14,
        "pickup": 0.32,
        "hit": 0.19,
        "explosion": 0.62,
        "ui-confirm": 0.18,
        "footstep": 0.09,
    }
    n = int(sr * durations[preset])
    buf = [0.0] * n
    dt = 1.0 / sr

    ph1 = 0.0
    ph2 = 0.0
    lp = 0.0
    hp_prev_in = 0.0
    hp_prev_out = 0.0
    bp_low = 0.0
    bp_band = 0.0

    for i in range(n):
        t = i * dt
        u = i / max(1, n - 1)
        noise = rng.signed()

        if preset == "jump":
            f1 = (210.0 + 350.0 * (u ** 0.72)) * pitch
            ph1 += math.tau * f1 * dt
            ph2 += math.tau * (f1 * 2.0) * dt
            hp_prev_out = 0.82 * (hp_prev_out + noise - hp_prev_in)
            hp_prev_in = noise
            transient = hp_prev_out * math.exp(-t * 140.0) * 0.38
            body = (_osc_tri(ph1) * 0.75 + math.sin(ph2) * 0.25) * math.exp(-t * 13.0)
            buf[i] = transient + body

        elif preset == "dash":
            fc = max(380.0, (3200.0 * math.exp(-t * 10.0) + 420.0) * pitch)
            f_svf = min(0.85, 2.0 * math.sin(math.pi * fc / sr))
            bp_low += f_svf * bp_band
            bp_high = noise - bp_low - 0.55 * bp_band
            bp_band += f_svf * bp_high
            f1 = (180.0 * math.exp(-t * 6.0) + 65.0) * pitch
            ph1 += math.tau * f1 * dt
            transient = math.sin(ph1) * math.exp(-t * 45.0) * 0.55
            body = (bp_band * 0.85 + _osc_saw(ph1) * 0.22) * math.exp(-t * 9.0)
            buf[i] = transient + body

        elif preset == "land":
            alpha = dt / (1.0 / (math.tau * 750.0) + dt)
            lp += alpha * (noise - lp)
            f1 = (125.0 * math.exp(-t * 22.0) + 44.0) * pitch
            ph1 += math.tau * f1 * dt
            transient = lp * math.exp(-t * 70.0) * 0.65
            body = math.sin(ph1) * math.exp(-t * 24.0) * 0.9
            buf[i] = transient + body

        elif preset == "pickup":
            f1 = (523.25 if t < 0.055 else 783.99) * pitch
            ph1 += math.tau * f1 * dt
            ph2 += math.tau * (2200.0 * pitch) * dt
            transient = math.sin(ph2) * math.exp(-t * 110.0) * 0.35
            env = math.exp(-(t if t < 0.055 else t - 0.055) * 11.5)
            body = (math.sin(ph1) * 0.78 + _osc_tri(ph1 * 2.0) * 0.22) * env
            buf[i] = transient + body

        elif preset == "hit":
            f1 = (190.0 * math.exp(-t * 18.0) + 48.0) * pitch
            ph1 += math.tau * f1 * dt
            transient = noise * math.exp(-t * 65.0) * 0.75
            body = (_osc_saw(ph1) * 0.65 + math.sin(ph1 * 0.5) * 0.55) * math.exp(-t * 18.0)
            buf[i] = math.tanh((transient + body) * 2.2) / math.tanh(2.2)

        elif preset == "explosion":
            fc = max(140.0, 2600.0 * math.exp(-t * 6.5))
            alpha = dt / (1.0 / (math.tau * fc) + dt)
            lp += alpha * (noise - lp)
            f1 = (130.0 * math.exp(-t * 10.0) + 26.0) * pitch
            ph1 += math.tau * f1 * dt
            crackle = noise * 0.35 if rng.next() < 0.025 and t < 0.35 else 0.0
            transient = noise * math.exp(-t * 48.0) * 0.8
            body = (lp * 0.95 + math.sin(ph1) * 0.65 + crackle) * math.exp(-t * 4.4)
            buf[i] = math.tanh((transient + body) * 1.9) / math.tanh(1.9)

        elif preset == "ui-confirm":
            f1 = (587.33 if t < 0.042 else 880.00) * pitch
            ph1 += math.tau * f1 * dt
            ph2 += math.tau * (1600.0 * pitch) * dt
            transient = math.sin(ph2) * math.exp(-t * 220.0) * 0.3
            env = math.exp(-(t if t < 0.042 else t - 0.042) * 18.0)
            buf[i] = transient + (math.sin(ph1) * 0.85 + math.sin(ph1 * 2.0) * 0.15) * env

        else:  # footstep
            alpha = dt / (1.0 / (math.tau * 950.0) + dt)
            lp += alpha * (noise - lp)
            f1 = (155.0 * math.exp(-t * 32.0) + 68.0) * pitch
            ph1 += math.tau * f1 * dt
            buf[i] = (lp * 0.65 + math.sin(ph1) * 0.6) * math.exp(-t * 38.0)

    # Subtle comb early-reflection tail for tonal/whoosh/explosion presets
    if preset in ("pickup", "dash", "explosion", "ui-confirm"):
        delay = int(sr * 0.022)
        decay = 0.24 if preset != "explosion" else 0.32
        for i in range(delay, n):
            buf[i] += decay * buf[i - delay]

    # 2ms fade-in + 5ms fade-out de-click & -1.5 dBFS peak normalization
    fi = max(1, int(sr * 0.002))
    fo = max(1, int(sr * 0.005))
    for i in range(min(fi, n)):
        buf[i] *= i / fi
    for i in range(min(fo, n)):
        buf[n - 1 - i] *= i / fo

    peak = max((abs(s) for s in buf), default=0.0)
    scale = (0.84 / peak) if peak > 1e-6 else 1.0
    return [s * scale for s in buf]


def _write_wav_mono16(path: Path, samples: list[float]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = bytearray(len(samples) * 2)
    for i, s in enumerate(samples):
        val = max(-32767, min(32767, int(round(s * 32767.0))))
        struct.pack_into("<h", pcm, i * 2, val)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SFX_SAMPLE_RATE)
        wf.writeframes(bytes(pcm))
    return path.stat().st_size


def forge_sfx_assets(
    preset: str,
    out_path: Path,
    seed: int = 1337,
    variants: int = 1,
    project_root: Path | None = None,
    raw_out: str = "",
) -> dict:
    if variants < 1 or variants > 6:
        raise ValueError(f"--variants must be between 1 and 6, got {variants}")
    proj = (project_root or out_path.parent).resolve()
    is_dir_target = (
        preset == "all"
        or out_path == proj
        or out_path.is_dir()
        or raw_out.endswith(("/", "\\"))
        or (variants > 1 and out_path.suffix.lower() != ".wav")
    )
    targets = list(SFX_PRESETS) if preset == "all" else [preset]
    written: list[dict] = []

    for name in targets:
        for v in range(variants):
            samples = _synthesize_sfx_samples(name, seed, v)
            if is_dir_target:
                fname = f"{name}.wav" if variants == 1 else f"{name}_v{v}.wav"
                candidate = out_path / fname
            elif variants == 1:
                candidate = out_path if out_path.suffix.lower() == ".wav" else out_path.with_suffix(".wav")
            else:
                candidate = out_path.with_name(f"{out_path.stem}_v{v}.wav")
            fpath = _resolve_out(proj, str(candidate))
            nbytes = _write_wav_mono16(fpath, samples)
            rel_path = fpath.relative_to(proj).as_posix()
            written.append({"preset": name, "variant": v, "path": rel_path, "bytes": nbytes, "samples": len(samples)})

    if preset == "all":
        pack_json = _resolve_out(proj, str(out_path / "sfx-pack.json"))
        pack_json.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "seed": seed,
                    "sample_rate": SFX_SAMPLE_RATE,
                    "license": "Original-Procedural",
                    "files": written,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    return {"preset": preset, "seed": seed, "variants": variants, "files": written}


# ---------------------------------------------------------------------------
# 2D Stylized Chibi / Creature Sprite-Sheet & Silhouette Audit Forge (RGBA PNG)
# ---------------------------------------------------------------------------

_SPRITE_COLORS: dict[str, dict[str, tuple[int, int, int]]] = {
    "autumn": {
        "ink": (42, 23, 20),
        "skin": (255, 241, 226),
        "hair": (164, 78, 45),
        "hair_hi": (246, 184, 130),
        "tunic": (247, 239, 225),
        "cape": (217, 68, 54),
        "hat": (92, 114, 60),
        "accent": (245, 184, 65),
        "weapon": (78, 224, 210),
        "boot": (111, 67, 42),
        "slime": (124, 194, 86),
        "slime_hi": (196, 238, 146),
    },
    "forest": {
        "ink": (34, 28, 24),
        "skin": (255, 242, 228),
        "hair": (122, 82, 48),
        "hair_hi": (228, 188, 128),
        "tunic": (232, 243, 229),
        "cape": (47, 133, 90),
        "hat": (47, 111, 78),
        "accent": (246, 211, 101),
        "weapon": (52, 211, 153),
        "boot": (90, 58, 41),
        "slime": (92, 186, 118),
        "slime_hi": (176, 236, 192),
    },
    "starlight": {
        "ink": (30, 22, 44),
        "skin": (255, 240, 234),
        "hair": (198, 212, 229),
        "hair_hi": (255, 255, 255),
        "tunic": (238, 242, 255),
        "cape": (67, 56, 202),
        "hat": (55, 48, 163),
        "accent": (250, 204, 21),
        "weapon": (56, 189, 248),
        "boot": (59, 44, 89),
        "slime": (132, 152, 238),
        "slime_hi": (208, 220, 255),
    },
    "ember": {
        "ink": (38, 18, 18),
        "skin": (252, 236, 222),
        "hair": (76, 59, 120),
        "hair_hi": (196, 181, 253),
        "tunic": (250, 232, 224),
        "cape": (225, 58, 42),
        "hat": (136, 36, 36),
        "accent": (251, 191, 36),
        "weapon": (251, 146, 60),
        "boot": (74, 38, 30),
        "slime": (238, 122, 72),
        "slime_hi": (253, 210, 154),
    },
}


class _SpriteCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.buf = bytearray(width * height * 4)

    def _blend(self, x: int, y: int, rgb: tuple[int, int, int], alpha: int = 255) -> None:
        if x < 0 or y < 0 or x >= self.w or y >= self.h or alpha <= 0:
            return
        idx = (y * self.w + x) * 4
        if alpha >= 255 or self.buf[idx + 3] == 0:
            self.buf[idx] = rgb[0]
            self.buf[idx + 1] = rgb[1]
            self.buf[idx + 2] = rgb[2]
            self.buf[idx + 3] = alpha
            return
        a = alpha / 255.0
        inv = 1.0 - a
        self.buf[idx] = int(rgb[0] * a + self.buf[idx] * inv)
        self.buf[idx + 1] = int(rgb[1] * a + self.buf[idx + 1] * inv)
        self.buf[idx + 2] = int(rgb[2] * a + self.buf[idx + 2] * inv)
        self.buf[idx + 3] = min(255, int(alpha + self.buf[idx + 3] * inv))

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, rgb: tuple[int, int, int], alpha: int = 255) -> None:
        if rx <= 0.2 or ry <= 0.2:
            return
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        inv_rx = 1.0 / rx
        inv_ry = 1.0 / ry
        for py in range(y0, y1 + 1):
            dy = (py + 0.5 - cy) * inv_ry
            dy2 = dy * dy
            for px in range(x0, x1 + 1):
                dx = (px + 0.5 - cx) * inv_rx
                if dx * dx + dy2 <= 1.0:
                    self._blend(px, py, rgb, alpha)

    def capsule(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        radius: float,
        rgb: tuple[int, int, int],
        alpha: int = 255,
    ) -> None:
        bx0 = max(0, int(math.floor(min(x0, x1) - radius - 1)))
        bx1 = min(self.w - 1, int(math.ceil(max(x0, x1) + radius + 1)))
        by0 = max(0, int(math.floor(min(y0, y1) - radius - 1)))
        by1 = min(self.h - 1, int(math.ceil(max(y0, y1) + radius + 1)))
        vx = x1 - x0
        vy = y1 - y0
        len2 = vx * vx + vy * vy
        r2 = radius * radius
        for py in range(by0, by1 + 1):
            for px in range(bx0, bx1 + 1):
                wx = px + 0.5 - x0
                wy = py + 0.5 - y0
                t = 0.0 if len2 < 1e-6 else max(0.0, min(1.0, (wx * vx + wy * vy) / len2))
                dx = wx - vx * t
                dy = wy - vy * t
                if dx * dx + dy * dy <= r2:
                    self._blend(px, py, rgb, alpha)

    def apply_ink_outline(self, x0: int, y0: int, size: int, ink: tuple[int, int, int]) -> None:
        orig = bytes(self.buf)
        for fy in range(size):
            py = y0 + fy
            for fx in range(size):
                px = x0 + fx
                idx = (py * self.w + px) * 4
                if orig[idx + 3] > 20:
                    continue
                hit = False
                for oy in (-1, 0, 1):
                    ny = py + oy
                    if ny < y0 or ny >= y0 + size:
                        continue
                    for ox in (-1, 0, 1):
                        nx = px + ox
                        if nx < x0 or nx >= x0 + size:
                            continue
                        if orig[(ny * self.w + nx) * 4 + 3] > 180:
                            hit = True
                            break
                    if hit:
                        break
                if hit:
                    self._blend(px, py, ink, 255)


def _draw_sprite_frame(
    canvas: _SpriteCanvas,
    s: int,
    archetype: str,
    pal: dict[str, tuple[int, int, int]],
    anim: str,
    frame_idx: int,
) -> None:
    phase = (frame_idx / 4.0) * math.tau
    cx = s * 0.44
    ground_y = s * 0.88
    bob = math.sin(phase) * s * (0.018 if anim == "idle" else 0.026)
    jump_lift = s * (0.075 if anim == "jump" and frame_idx in (1, 2) else (0.035 if anim == "jump" else 0.0))
    stride = math.sin(phase) * s * (0.068 if anim == "run" else 0.0)
    atk_swing = (frame_idx / 3.0) if anim == "attack" else 0.0

    # Soft contact shadow strictly on ground_y
    sh_scale = max(0.45, 1.0 - jump_lift / (s * 0.25))
    canvas.ellipse(cx, ground_y + s * 0.02, s * 0.17 * sh_scale, s * 0.04 * sh_scale, pal["ink"], 72)

    if archetype == "moss-slime":
        sy = 1.0 + math.sin(phase) * 0.08 - (0.18 if anim == "attack" and frame_idx == 2 else 0.0)
        sx = 1.0 / math.sqrt(max(0.65, sy))
        by = ground_y - jump_lift - s * 0.18 * sy
        canvas.ellipse(cx, by, s * 0.22 * sx, s * 0.18 * sy, pal["slime"])
        canvas.ellipse(cx, by - s * 0.12 * sy, s * 0.125 * sx, s * 0.105 * sy, pal["slime"])
        canvas.ellipse(cx - s * 0.07, by - s * 0.06, s * 0.048, s * 0.075, pal["slime_hi"], 190)
        # Sprout leaf
        canvas.capsule(cx, by - s * 0.19 * sy, cx + s * 0.095, by - s * 0.26 * sy, s * 0.036, pal["hat"])
        # Glossy eyes
        canvas.ellipse(cx - s * 0.07, by + s * 0.01, s * 0.028, s * 0.032, pal["ink"])
        canvas.ellipse(cx + s * 0.07, by + s * 0.01, s * 0.028, s * 0.032, pal["ink"])
        canvas.apply_ink_outline(0, 0, s, pal["ink"])
        return

    base_y = ground_y - jump_lift - abs(bob if anim == "run" else 0.0)
    head_y = base_y - s * 0.44 + bob
    torso_y = base_y - s * 0.22 + bob * 0.5

    # Trailing cape behind body (negative space on trailing side)
    cape_wave = math.sin(phase + 0.7) * s * 0.035
    canvas.capsule(cx - s * 0.07, torso_y - s * 0.03, cx - s * 0.21, torso_y + s * 0.13 + cape_wave, s * 0.07, pal["cape"])
    canvas.capsule(cx - s * 0.18, torso_y + s * 0.12 + cape_wave, cx - s * 0.23, torso_y + s * 0.16 + cape_wave, s * 0.026, pal["accent"])

    # Legs & cuffed boots
    canvas.capsule(cx - s * 0.055 - stride * 0.5, torso_y + s * 0.08, cx - s * 0.055 - stride, base_y - s * 0.04, s * 0.052, pal["boot"])
    canvas.capsule(cx + s * 0.055 + stride * 0.5, torso_y + s * 0.08, cx + s * 0.055 + stride, base_y - s * 0.04, s * 0.052, pal["boot"])

    # Tunic torso + belt + scarf
    canvas.ellipse(cx, torso_y + s * 0.02, s * 0.11, s * 0.11, pal["tunic"])
    canvas.capsule(cx - s * 0.095, torso_y + s * 0.06, cx + s * 0.095, torso_y + s * 0.06, s * 0.024, pal["boot"])
    canvas.ellipse(cx, torso_y + s * 0.06, s * 0.03, s * 0.026, pal["accent"])
    canvas.ellipse(cx, torso_y - s * 0.075, s * 0.12, s * 0.042, pal["cape"])

    # 2.5-head Chibi Head + Hair + Specular Halo
    canvas.ellipse(cx, head_y, s * 0.165, s * 0.155, pal["skin"])
    canvas.ellipse(cx, head_y - s * 0.065, s * 0.185, s * 0.12, pal["hair"])
    canvas.ellipse(cx - s * 0.14, head_y + s * 0.02, s * 0.055, s * 0.095, pal["hair"])
    canvas.ellipse(cx + s * 0.14, head_y + s * 0.02, s * 0.052, s * 0.088, pal["hair"])
    canvas.ellipse(cx, head_y - s * 0.10, s * 0.105, s * 0.028, pal["hair_hi"])
    # Spring ahoge
    canvas.capsule(cx - s * 0.02, head_y - s * 0.16, cx + s * 0.055, head_y - s * 0.22 + bob * 0.5, s * 0.024, pal["hair"])

    # Glossy expressive Maple-style eyes (unobstructed!)
    canvas.ellipse(cx - s * 0.048, head_y + s * 0.028, s * 0.03, s * 0.04, pal["ink"])
    canvas.ellipse(cx + s * 0.065, head_y + s * 0.028, s * 0.03, s * 0.04, pal["ink"])
    canvas.ellipse(cx - s * 0.055, head_y + s * 0.015, s * 0.012, s * 0.014, (255, 255, 255))
    canvas.ellipse(cx + s * 0.058, head_y + s * 0.015, s * 0.012, s * 0.014, (255, 255, 255))

    # Archetype headgear (kept cleanly inside cell margin [2, s-2])
    if archetype == "chibi-mage":
        canvas.ellipse(cx, head_y - s * 0.125, s * 0.21, s * 0.05, pal["hat"])
        canvas.capsule(cx - s * 0.05, head_y - s * 0.14, cx + s * 0.06, head_y - s * 0.23, s * 0.058, pal["hat"])
        canvas.ellipse(cx + s * 0.02, head_y - s * 0.135, s * 0.036, s * 0.026, pal["accent"])
    elif archetype == "chibi-ranger":
        canvas.ellipse(cx, head_y - s * 0.135, s * 0.15, s * 0.05, pal["accent"])
        canvas.capsule(cx - s * 0.05, head_y - s * 0.17, cx - s * 0.10, head_y - s * 0.225, s * 0.028, pal["hat"])
        canvas.capsule(cx + s * 0.05, head_y - s * 0.17, cx + s * 0.10, head_y - s * 0.225, s * 0.028, pal["hat"])
    else:  # chibi-knight leaf beret
        canvas.ellipse(cx - s * 0.01, head_y - s * 0.145, s * 0.18, s * 0.072, pal["hat"])
        canvas.ellipse(cx + s * 0.13, head_y - s * 0.125, s * 0.05, s * 0.05, pal["cape"])

    # Leading Arm & Outward-Separated Stylized Weapon (clear negative space outside face!)
    hand_x = cx + s * 0.15
    hand_y = torso_y + s * 0.02
    canvas.capsule(cx + s * 0.085, torso_y - s * 0.02, hand_x, hand_y, s * 0.034, pal["tunic"])
    canvas.ellipse(hand_x, hand_y, s * 0.034, s * 0.034, pal["boot"])

    w_ang = -0.82 + atk_swing * 1.85 + math.sin(phase) * 0.05
    w_len = s * (0.28 if archetype == "chibi-knight" else (0.26 if archetype == "chibi-mage" else 0.22))
    tip_x = hand_x + math.cos(w_ang) * w_len
    tip_y = hand_y + math.sin(w_ang) * w_len

    if archetype == "chibi-mage":
        canvas.capsule(hand_x, hand_y, tip_x, tip_y, s * 0.02, pal["boot"])
        canvas.ellipse(tip_x, tip_y, s * 0.06, s * 0.06, pal["accent"])
        canvas.ellipse(tip_x, tip_y, s * 0.028, s * 0.028, pal["weapon"])
    elif archetype == "chibi-ranger":
        canvas.capsule(hand_x, hand_y, tip_x, tip_y, s * 0.03, pal["weapon"])
        # Twin offhand dagger on trailing side
        canvas.capsule(cx - s * 0.13, torso_y + s * 0.02, cx - s * 0.24, torso_y - s * 0.09, s * 0.026, pal["weapon"])
    else:  # chibi-knight crystal broadsword
        canvas.capsule(hand_x, hand_y, tip_x, tip_y, s * 0.04, pal["weapon"])
        canvas.ellipse(hand_x + math.cos(w_ang) * s * 0.045, hand_y + math.sin(w_ang) * s * 0.045, s * 0.055, s * 0.028, pal["accent"])

    if anim == "attack" and frame_idx in (1, 2):
        # Crisp bright slash gleam contained inside frame bounds
        gx1 = min(s - 3.5, tip_x + s * 0.03)
        canvas.capsule(tip_x, tip_y - s * 0.05, gx1, tip_y + s * 0.08, s * 0.022, pal["accent"], 210)

    canvas.apply_ink_outline(0, 0, s, pal["ink"])


def forge_sprite_sheet(
    archetype: str,
    palette: str,
    out_dir: Path,
    frame_size: int = 64,
    seed: int = 1337,
    project_root: Path | None = None,
) -> dict:
    if archetype not in SPRITE_ARCHETYPES:
        raise ValueError(f"Unknown sprite archetype '{archetype}'. Valid: {', '.join(SPRITE_ARCHETYPES)}")
    if palette not in SPRITE_PALETTES:
        raise ValueError(f"Unknown sprite palette '{palette}'. Valid: {', '.join(SPRITE_PALETTES)}")
    if frame_size < 32 or frame_size > 256:
        raise ValueError(f"--frame-size must be between 32 and 256, got {frame_size}")

    proj = (project_root or out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    pal = _SPRITE_COLORS[palette]
    anims = ("idle", "run", "jump", "attack")
    cols = 4
    rows = len(anims)
    sheet_w = cols * frame_size
    sheet_h = rows * frame_size
    sheet_buf = bytearray(sheet_w * sheet_h * 4)

    frame_metrics: list[dict] = []
    for r, anim in enumerate(anims):
        for c in range(cols):
            ox = c * frame_size
            oy = r * frame_size
            # Render each frame in an isolated cell canvas -> 0% cross-frame bleed + 16x faster outline pass
            cell = _SpriteCanvas(frame_size, frame_size)
            _draw_sprite_frame(cell, frame_size, archetype, pal, anim, c)
            opaque = 0
            min_x, max_x = frame_size, -1
            min_y, max_y = frame_size, -1
            row_bytes = frame_size * 4
            for fy in range(frame_size):
                src_row = fy * row_bytes
                dst_row = ((oy + fy) * sheet_w + ox) * 4
                sheet_buf[dst_row : dst_row + row_bytes] = cell.buf[src_row : src_row + row_bytes]
                for fx in range(frame_size):
                    a = cell.buf[src_row + fx * 4 + 3]
                    if a >= 180:
                        opaque += 1
                        if fx < min_x:
                            min_x = fx
                        if fx > max_x:
                            max_x = fx
                        if fy < min_y:
                            min_y = fy
                        if fy > max_y:
                            max_y = fy
            coverage = opaque / float(frame_size * frame_size)
            frame_metrics.append(
                {
                    "anim": anim,
                    "frame": c,
                    "x": ox,
                    "y": oy,
                    "w": frame_size,
                    "h": frame_size,
                    "alpha_coverage": round(coverage, 4),
                    "bbox": [min_x, min_y, max_x - min_x + 1, max_y - min_y + 1] if max_x >= min_x else [0, 0, 0, 0],
                }
            )

    sheet_path = _resolve_out(proj, str(out_dir / "sheet.png"))
    _write_png_rgba(sheet_path, sheet_w, sheet_h, bytes(sheet_buf))

    # Build solid-black Silhouette Audit sheet on warm studio parchment (#FAF5EB)
    sil_rgb = bytearray(sheet_w * sheet_h * 3)
    for i in range(sheet_w * sheet_h):
        a = sheet_buf[i * 4 + 3]
        if a >= 180:
            sil_rgb[i * 3 : i * 3 + 3] = b"\x16\x11\x10"
        else:
            sil_rgb[i * 3 : i * 3 + 3] = b"\xfa\xf5\xeb"
    sil_path = _resolve_out(proj, str(out_dir / "silhouette.png"))
    _write_png_rgb(sil_path, sheet_w, sheet_h, bytes(sil_rgb))

    coverages = [m["alpha_coverage"] for m in frame_metrics]
    atlas = {
        "schema_version": 1,
        "archetype": archetype,
        "palette": palette,
        "seed": seed,
        "license": "Original-Procedural",
        "sheet": "sheet.png",
        "silhouette_audit": "silhouette.png",
        "frame_size": frame_size,
        "columns": cols,
        "rows": rows,
        "pivot": {"x": 0.44, "y": 0.88},
        "animations": {
            anim: {"row": idx, "frames": cols, "fps": 8 if anim == "idle" else 12}
            for idx, anim in enumerate(anims)
        },
        "silhouette_metrics": {
            "min_coverage": min(coverages),
            "max_coverage": max(coverages),
            "readable": all(0.08 <= c <= 0.65 for c in coverages),
        },
        "frames": frame_metrics,
    }
    atlas_path = _resolve_out(proj, str(out_dir / "atlas.json"))
    atlas_path.write_text(json.dumps(atlas, indent=2) + "\n", encoding="utf-8")
    return {
        "archetype": archetype,
        "palette": palette,
        "width": sheet_w,
        "height": sheet_h,
        "frame_size": frame_size,
        "sheet_bytes": sheet_path.stat().st_size,
        "readable": atlas["silhouette_metrics"]["readable"],
    }


# ---------------------------------------------------------------------------
# Parametric Headless Blender bpy Script Emitter (Isolated Authoring Tool)
# ---------------------------------------------------------------------------

def emit_blender_recipe(archetype: str, out_script: Path, glb_out: str, seed: int = 1337) -> Path:
    if archetype not in MESH_ARCHETYPES:
        raise ValueError(f"Unknown archetype '{archetype}'. Valid: {', '.join(MESH_ARCHETYPES)}")

    script = f'''"""Auto-generated Patpat Game Studio Blender bpy recipe ({archetype}, seed={seed}).
Run headless: blender --background --python {out_script.name}
Note: Exported .glb/.png assets remain 100% yours (Original-Blender); never import bpy into game runtimes.
"""
import math
import bpy

SEED = {seed}
ARCHETYPE = {archetype!r}
EXPORT_GLB = {glb_out!r}


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def add_beveled_part(name, size, location, color_rgba, roughness=0.42, metallic=0.25):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bev = obj.modifiers.new(name="Bevel", type="BEVEL")
    bev.width = min(size) * 0.12
    bev.segments = 2
    bev.use_clamp_overlap = True
    wn = obj.modifiers.new(name="WeightedNormal", type="WEIGHTED_NORMAL")
    wn.keep_sharp = True
    mat = bpy.data.materials.new(name=f"Mat_{{name}}")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color_rgba
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    obj.data.materials.append(mat)
    return obj


def build():
    clear_scene()
    hue = ((SEED * 2654435761) & 0xFFFF) / 65536.0
    primary = (0.22 + 0.14 * hue, 0.68, 0.92, 1.0)
    accent = (0.50, 0.34 + 0.14 * hue, 0.88, 1.0)
    if ARCHETYPE in ("stylized-biped", "hero-bot", "armored-knight"):
        add_beveled_part("Hips", (0.42, 0.26, 0.18), (0.0, 0.0, 0.68), (0.16, 0.21, 0.29, 1.0), 0.55, 0.25)
        add_beveled_part("Chest", (0.54, 0.32, 0.44), (0.0, 0.0, 0.96), primary, 0.38, 0.35)
        add_beveled_part("Head", (0.38, 0.36, 0.36), (0.0, 0.0, 1.34), primary, 0.34, 0.35)
        add_beveled_part("Visor", (0.32, 0.08, 0.10), (0.0, 0.19, 1.37), (0.96, 0.84, 0.28, 1.0), 0.18, 0.10)
        for side, sx in (("L", -0.15), ("R", 0.15)):
            add_beveled_part(f"Leg_{{side}}", (0.17, 0.17, 0.60), (sx, 0.0, 0.30), accent, 0.45, 0.25)
        for side, sx in (("L", -0.38), ("R", 0.38)):
            add_beveled_part(f"Arm_{{side}}", (0.15, 0.15, 0.50), (sx, 0.0, 0.92), primary, 0.42, 0.30)
    elif ARCHETYPE == "chamfer-platform":
        add_beveled_part("CoreBlock", (3.0, 2.0, 0.88), (0.0, 0.0, 0.44), (0.20, 0.25, 0.34, 1.0), 0.72, 0.18)
        add_beveled_part("TopCap", (3.2, 2.2, 0.12), (0.0, 0.0, 0.94), (0.36, 0.44, 0.56, 1.0), 0.46, 0.32)
    elif ARCHETYPE == "crystal-shard":
        add_beveled_part("CrystalCore", (0.7, 0.7, 1.3), (0.0, 0.0, 0.65), (0.96, 0.84, 0.28, 1.0), 0.18, 0.55)
        add_beveled_part("Halo", (0.95, 0.95, 0.08), (0.0, 0.0, 0.65), primary, 0.28, 0.60)
    elif ARCHETYPE == "beacon-sentinel":
        add_beveled_part("PylonBase", (0.7, 0.7, 0.9), (0.0, 0.0, 0.45), (0.18, 0.22, 0.30, 1.0), 0.62, 0.30)
        add_beveled_part("HazardCore", (0.65, 0.65, 0.65), (0.0, 0.0, 1.22), (0.92, 0.26, 0.42, 1.0), 0.25, 0.40)
    elif ARCHETYPE == "pine-tree":
        add_beveled_part("Trunk", (0.32, 0.32, 0.90), (0.0, 0.0, 0.45), (0.38, 0.25, 0.16, 1.0), 0.88, 0.0)
        add_beveled_part("CanopyMid", (1.4, 1.4, 1.1), (0.0, 0.0, 1.35), (0.16, 0.48, 0.29, 1.0), 0.84, 0.0)
        add_beveled_part("CanopyTop", (0.9, 0.9, 0.9), (0.0, 0.0, 2.15), (0.20, 0.56, 0.34, 1.0), 0.82, 0.0)
    else:
        add_beveled_part("CrateBody", (0.96, 0.96, 0.96), (0.0, 0.0, 0.48), (0.58, 0.41, 0.24, 1.0), 0.78, 0.05)
        add_beveled_part("Reinforcement", (1.04, 1.04, 0.18), (0.0, 0.0, 0.48), (0.18, 0.22, 0.30, 1.0), 0.45, 0.55)

    bpy.ops.export_scene.gltf(
        filepath=EXPORT_GLB,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
    )
    print(f"Exported {{ARCHETYPE}} -> {{EXPORT_GLB}}")


if __name__ == "__main__":
    build()
'''
    out_script.parent.mkdir(parents=True, exist_ok=True)
    out_script.write_text(script, encoding="utf-8")
    return out_script


# ---------------------------------------------------------------------------
# Zero-Dependency Binary .glb Integrity, Animation & Budget Auditor
# ---------------------------------------------------------------------------

def inspect_glb(path: Path) -> dict:
    raw = path.read_bytes()
    if len(raw) < 20:
        raise ValueError(f"File too small to be a valid GLB: {path}")
    magic, version, length = struct.unpack_from("<4sII", raw, 0)
    if magic != b"glTF" or version != 2:
        raise ValueError(f"Invalid GLB header (magic={magic!r}, version={version})")
    if length != len(raw):
        raise ValueError(f"GLB length mismatch: header={length}, actual={len(raw)}")

    chunk_len, chunk_type = struct.unpack_from("<I4s", raw, 12)
    if chunk_type != b"JSON":
        raise ValueError(f"First GLB chunk must be JSON, got {chunk_type!r}")
    if chunk_len % 4 != 0 or 20 + chunk_len > len(raw):
        raise ValueError(f"Invalid JSON chunk bounds (len={chunk_len}, file={len(raw)})")
    doc = json.loads(raw[20 : 20 + chunk_len].decode("utf-8"))

    buffers = doc.get("buffers", [])
    bin_offset = 20 + chunk_len
    declared_bin_len = int(buffers[0].get("byteLength", 0)) if buffers else 0
    bin_data = b""
    if declared_bin_len > 0:
        if bin_offset + 8 > len(raw):
            raise ValueError("Missing BIN chunk for declared glTF buffer")
        bin_len, bin_type = struct.unpack_from("<I4s", raw, bin_offset)
        if bin_type != b"BIN\x00":
            raise ValueError(f"Second GLB chunk must be BIN, got {bin_type!r}")
        if bin_len % 4 != 0 or bin_offset + 8 + bin_len != len(raw):
            raise ValueError(f"Truncated or misaligned BIN chunk (bin_len={bin_len}, file={len(raw)})")
        if bin_len < declared_bin_len:
            raise ValueError(f"BIN chunk ({bin_len}) smaller than buffer byteLength ({declared_bin_len})")
        bin_data = raw[bin_offset + 8 : bin_offset + 8 + bin_len]

    accessors = doc.get("accessors", [])
    buffer_views = doc.get("bufferViews", [])
    nodes = doc.get("nodes", [])

    for bv in buffer_views:
        bv_off = int(bv.get("byteOffset", 0))
        bv_len = int(bv.get("byteLength", 0))
        if bv_off < 0 or bv_len < 0 or (declared_bin_len > 0 and bv_off + bv_len > declared_bin_len):
            raise ValueError(f"BufferView out of bounds (offset={bv_off}, len={bv_len}, buf={declared_bin_len})")

    total_tris = 0
    for mesh in doc.get("meshes", []):
        for prim in mesh.get("primitives", []):
            mode = int(prim.get("mode", 4))
            if mode != 4:
                raise ValueError(f"Unsupported non-TRIANGLES primitive mode: {mode}")
            pos_idx = prim.get("attributes", {}).get("POSITION")
            if pos_idx is None or not (0 <= pos_idx < len(accessors)):
                raise ValueError("Primitive missing valid POSITION accessor")
            pos_acc = accessors[pos_idx]
            pmin = pos_acc.get("min")
            pmax = pos_acc.get("max")
            if not (isinstance(pmin, list) and isinstance(pmax, list) and len(pmin) == 3 and len(pmax) == 3):
                raise ValueError("POSITION accessor missing 3D min/max bounds")
            if not all(math.isfinite(float(v)) for v in (*pmin, *pmax)):
                raise ValueError("POSITION accessor contains non-finite bounds")

            if "indices" in prim:
                idx_id = prim["indices"]
                if not (0 <= idx_id < len(accessors)):
                    raise ValueError(f"Invalid indices accessor index: {idx_id}")
                acc = accessors[idx_id]
                total_tris += int(acc.get("count", 0)) // 3
            else:
                total_tris += int(pos_acc.get("count", 0)) // 3

    # Strict glTF 2.0 Animation validation (timestamps, bufferView.target, unit quaternions)
    if "animations" in doc:
        anims = doc["animations"]
        if not isinstance(anims, list) or len(anims) == 0:
            raise ValueError("glTF 'animations' property must be a non-empty list when present")
        for anim in anims:
            samplers = anim.get("samplers", [])
            channels = anim.get("channels", [])
            seen_targets: set[tuple[int, str]] = set()
            for ch in channels:
                s_idx = ch.get("sampler")
                tgt = ch.get("target", {})
                n_idx = tgt.get("node")
                t_path = tgt.get("path")
                if not (isinstance(s_idx, int) and 0 <= s_idx < len(samplers)):
                    raise ValueError(f"Invalid animation sampler index: {s_idx}")
                if not (isinstance(n_idx, int) and 0 <= n_idx < len(nodes)):
                    raise ValueError(f"Invalid animation target node: {n_idx}")
                if t_path not in {"translation", "rotation", "scale", "weights"}:
                    raise ValueError(f"Invalid animation target path: {t_path}")
                if (n_idx, t_path) in seen_targets:
                    raise ValueError(f"Duplicate animation channel target ({n_idx}, {t_path})")
                seen_targets.add((n_idx, t_path))

                sampler = samplers[s_idx]
                in_id = sampler.get("input")
                out_id = sampler.get("output")
                if not (isinstance(in_id, int) and 0 <= in_id < len(accessors)):
                    raise ValueError(f"Invalid animation input accessor: {in_id}")
                if not (isinstance(out_id, int) and 0 <= out_id < len(accessors)):
                    raise ValueError(f"Invalid animation output accessor: {out_id}")

                in_acc = accessors[in_id]
                out_acc = accessors[out_id]
                if in_acc.get("componentType") != 5126 or in_acc.get("type") != "SCALAR" or int(in_acc.get("count", 0)) < 1:
                    raise ValueError("Animation input accessor must be float32 SCALAR with count >= 1")
                in_bv_idx = in_acc.get("bufferView")
                out_bv_idx = out_acc.get("bufferView")
                if not (isinstance(in_bv_idx, int) and 0 <= in_bv_idx < len(buffer_views)):
                    raise ValueError(f"Invalid animation input bufferView: {in_bv_idx}")
                if not (isinstance(out_bv_idx, int) and 0 <= out_bv_idx < len(buffer_views)):
                    raise ValueError(f"Invalid animation output bufferView: {out_bv_idx}")
                in_bv = buffer_views[in_bv_idx]
                out_bv = buffer_views[out_bv_idx]
                if "target" in in_bv or "target" in out_bv:
                    raise ValueError("Animation bufferViews must omit 'target' per glTF 2.0 §3.6.2.1")

                t_count = int(in_acc["count"])
                t_off = int(in_bv.get("byteOffset", 0)) + int(in_acc.get("byteOffset", 0))
                if t_off < 0 or t_off + t_count * 4 > len(bin_data):
                    raise ValueError("Animation input timestamps exceed BIN chunk bounds")
                times = struct.unpack_from(f"<{t_count}f", bin_data, t_off)
                if any(not math.isfinite(t) or t < 0.0 for t in times):
                    raise ValueError("Animation timestamps must be finite and >= 0")
                for k in range(len(times) - 1):
                    if not (times[k] < times[k + 1]):
                        raise ValueError(f"Animation timestamps not strictly increasing: {times[k]} >= {times[k + 1]}")
                tmin, tmax = in_acc.get("min"), in_acc.get("max")
                if not (isinstance(tmin, list) and isinstance(tmax, list) and len(tmin) == 1 and len(tmax) == 1):
                    raise ValueError("Animation input accessor missing min/max")
                if abs(times[0] - float(tmin[0])) > 1e-4 or abs(times[-1] - float(tmax[0])) > 1e-4:
                    raise ValueError("Animation input min/max mismatch with binary timestamps")

                interp = sampler.get("interpolation", "LINEAR")
                if interp not in {"LINEAR", "STEP", "CUBICSPLINE"}:
                    raise ValueError(f"Unsupported animation interpolation: {interp}")
                factor = 3 if interp == "CUBICSPLINE" else 1
                out_count = int(out_acc.get("count", 0))

                if t_path in {"translation", "rotation", "scale"}:
                    expected_type = "VEC4" if t_path == "rotation" else "VEC3"
                    if out_acc.get("type") != expected_type:
                        raise ValueError(f"Animation output type '{out_acc.get('type')}' != expected '{expected_type}'")
                    if out_count != t_count * factor:
                        raise ValueError(f"Animation output count ({out_count}) != expected ({t_count * factor})")
                elif t_path == "weights":
                    if out_acc.get("type") != "SCALAR" or out_count < t_count * factor or out_count % (t_count * factor) != 0:
                        raise ValueError(f"Invalid morph weights animation output count ({out_count})")

                if t_path == "rotation" and out_acc.get("componentType") == 5126:
                    q_off = int(out_bv.get("byteOffset", 0)) + int(out_acc.get("byteOffset", 0))
                    if q_off < 0 or q_off + out_count * 16 > len(bin_data):
                        raise ValueError("Animation rotation output exceeds BIN chunk bounds")
                    for k in range(t_count):
                        elem_idx = (3 * k + 1) if interp == "CUBICSPLINE" else k
                        qx, qy, qz, qw = struct.unpack_from("<4f", bin_data, q_off + elem_idx * 16)
                        if not all(math.isfinite(c) for c in (qx, qy, qz, qw)):
                            raise ValueError("Non-finite rotation quaternion")
                        norm = math.sqrt(qx * qx + qy * qy + qz * qz + qw * qw)
                        if abs(norm - 1.0) > 1e-3:
                            raise ValueError(f"Non-unit animation quaternion (norm={norm:.5f})")

    anim_list = doc.get("animations", [])
    return {
        "path": str(path),
        "bytes": len(raw),
        "generator": doc.get("asset", {}).get("generator", "unknown"),
        "nodes": len(nodes),
        "meshes": len(doc.get("meshes", [])),
        "materials": len(doc.get("materials", [])),
        "skins": len(doc.get("skins", [])),
        "animations": len(anim_list),
        "animation_names": [a.get("name", f"anim_{i}") for i, a in enumerate(anim_list)],
        "triangles": total_tris,
    }


def _register_asset(project_dir: Path, entry: dict) -> None:
    manifest_path = project_dir / "asset-manifest.json"
    if manifest_path.is_file():
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        data = {"schema_version": 2, "slug": project_dir.name, "assets": []}
    assets = [a for a in data.get("assets", []) if a.get("id") != entry["id"]]
    assets.append(entry)
    data["assets"] = assets
    manifest_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="asset_forge.py", description="Patpat Game Studio Asset, PBR, Audio & Character Forge")
    sub = p.add_subparsers(dest="cmd", required=True)

    pp = sub.add_parser("pbr", help="Bake seamless tileable PBR texture pack + ORM + preview")
    pp.add_argument("--project", default=".", help="Project root directory")
    pp.add_argument("--material", choices=MATERIAL_PRESETS, required=True)
    pp.add_argument("--size", type=int, default=256, help="Power-of-two resolution (16..2048)")
    pp.add_argument("--seed", type=int, default=1337)
    pp.add_argument("--out", required=True, help="Output directory (inside --project)")
    pp.add_argument("--no-preview", action="store_true")
    pp.add_argument("--register", action="store_true", help="Register asset in asset-manifest.json")

    pm = sub.add_parser("mesh", help="Generate binary glTF 2.0 (.glb) articulated animated character or prop")
    pm.add_argument("--project", default=".")
    pm.add_argument("--archetype", choices=MESH_ARCHETYPES, required=True)
    pm.add_argument("--seed", type=int, default=1337)
    pm.add_argument("--out", required=True, help="Output .glb file path (inside --project)")
    pm.add_argument("--no-anim", action="store_true", help="Omit baked Idle/Run/Jump animations on character archetypes")
    pm.add_argument("--register", action="store_true")

    psp = sub.add_parser("sprite", help="Generate 2D transparent RGBA stylized sprite sheet + silhouette audit + atlas.json")
    psp.add_argument("--project", default=".")
    psp.add_argument("--archetype", choices=SPRITE_ARCHETYPES, required=True)
    psp.add_argument("--palette", choices=SPRITE_PALETTES, default="autumn")
    psp.add_argument("--frame-size", type=int, default=64, help="Square frame size in pixels (32..256)")
    psp.add_argument("--seed", type=int, default=1337)
    psp.add_argument("--out", required=True, help="Output directory (inside --project)")
    psp.add_argument("--register", action="store_true")

    ps = sub.add_parser("sfx", help="Synthesize offline 16-bit PCM .wav SFX (Transient+Body+Tail)")
    ps.add_argument("--project", default=".")
    ps.add_argument("--preset", choices=(*SFX_PRESETS, "all"), required=True)
    ps.add_argument("--seed", type=int, default=1337)
    ps.add_argument("--variants", type=int, default=1, help="Pitch/pentatonic variants per preset (1..6)")
    ps.add_argument("--out", required=True, help="Output .wav path or directory (inside --project)")
    ps.add_argument("--register", action="store_true")

    pb = sub.add_parser("bpy", help="Emit parametric headless Blender bpy recipe script")
    pb.add_argument("--project", default=".")
    pb.add_argument("--archetype", choices=MESH_ARCHETYPES, required=True)
    pb.add_argument("--seed", type=int, default=1337)
    pb.add_argument("--out", required=True, help="Output .py Blender script path (inside --project)")
    pb.add_argument("--glb", default="output.glb", help="Target .glb export path (inside --project)")
    pb.add_argument("--run", action="store_true", help="Execute headless via system `blender` if installed")

    pi = sub.add_parser("inspect", help="Audit binary .glb integrity, animations, and triangle budget")
    pi.add_argument("glb", help="Path to .glb file")
    pi.add_argument("--max-tris", type=int, default=50000)

    return p


def _resolve_out(project: Path, out: str) -> Path:
    proj = project.resolve()
    raw_p = Path(out).expanduser()
    candidate = raw_p if raw_p.is_absolute() else (proj / raw_p)
    if candidate.is_symlink():
        raise ValueError(f"Refusing symlink output target: {out}")
    resolved = candidate.resolve()
    if not resolved.is_relative_to(proj):
        raise ValueError(f"Output path '{out}' escapes --project root '{proj}'")
    return resolved


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return _dispatch(args)
    except ValueError as exc:
        print(f"FORGE ERROR: {exc}", file=sys.stderr)
        return 1


def _dispatch(args: argparse.Namespace) -> int:
    if args.cmd == "pbr":
        proj = Path(args.project).expanduser().resolve()
        out_dir = _resolve_out(proj, args.out)
        forge_pbr_pack(args.material, out_dir, args.size, args.seed, write_preview=not args.no_preview, project_root=proj)
        if args.register:
            rel = out_dir.relative_to(proj).as_posix()
            _register_asset(
                proj,
                {
                    "id": f"pbr-{args.material}-{args.seed}",
                    "path": rel,
                    "type": "pbr-material",
                    "license": "Original-Procedural",
                    "source": "Patpat Game Studio Asset Forge",
                    "budget_ok": args.size <= 1024,
                },
            )
        print(f"FORGED PBR ({args.material}, {args.size}px) -> {out_dir}")
        return 0

    if args.cmd == "mesh":
        proj = Path(args.project).expanduser().resolve()
        out_glb = _resolve_out(proj, args.out)
        info = forge_glb_mesh(args.archetype, out_glb, args.seed, include_animations=not args.no_anim)
        if args.register:
            rel = out_glb.relative_to(proj).as_posix()
            _register_asset(
                proj,
                {
                    "id": f"mesh-{args.archetype}-{args.seed}",
                    "path": rel,
                    "type": "3d-glb",
                    "license": "Original-Procedural",
                    "source": "Patpat Game Studio Asset Forge",
                    "budget_ok": info["triangles"] <= 15000,
                },
            )
        print(
            f"FORGED GLB ({args.archetype}, {info['nodes']} nodes, {info['animations']} anims, "
            f"{info['triangles']} tris, {info['bytes']} B) -> {out_glb}"
        )
        return 0

    if args.cmd == "sprite":
        proj = Path(args.project).expanduser().resolve()
        out_dir = _resolve_out(proj, args.out)
        info = forge_sprite_sheet(args.archetype, args.palette, out_dir, args.frame_size, args.seed, project_root=proj)
        if args.register:
            rel = out_dir.relative_to(proj).as_posix()
            _register_asset(
                proj,
                {
                    "id": f"sprite-{args.archetype}-{args.palette}-{args.seed}",
                    "path": rel,
                    "type": "2d-sprite-sheet",
                    "license": "Original-Procedural",
                    "source": "Patpat Game Studio 2D Sprite Forge",
                    "budget_ok": info["readable"] and info["sheet_bytes"] <= 1_048_576,
                },
            )
        print(
            f"FORGED SPRITE ({args.archetype}/{args.palette}, {info['width']}x{info['height']}px, "
            f"readable={info['readable']}) -> {out_dir}"
        )
        return 0

    if args.cmd == "sfx":
        proj = Path(args.project).expanduser().resolve()
        out_target = _resolve_out(proj, args.out)
        info = forge_sfx_assets(args.preset, out_target, args.seed, args.variants, project_root=proj, raw_out=args.out)
        if args.register:
            reg_path = (proj / info["files"][0]["path"]) if len(info["files"]) == 1 else out_target
            rel = reg_path.resolve().relative_to(proj).as_posix()
            _register_asset(
                proj,
                {
                    "id": f"sfx-pack-{args.seed}" if args.preset == "all" else f"sfx-{args.preset}-{args.seed}",
                    "path": rel,
                    "type": "audio-sfx",
                    "license": "Original-Procedural",
                    "source": "Patpat Game Studio Asset Forge",
                    "budget_ok": all(f["bytes"] <= 512_000 for f in info["files"]),
                },
            )
        print(f"FORGED SFX ({args.preset}, {len(info['files'])} wav file(s)) -> {out_target}")
        return 0

    if args.cmd == "bpy":
        proj = Path(args.project).expanduser().resolve()
        out_py = _resolve_out(proj, args.out)
        glb_path = _resolve_out(proj, args.glb)
        emit_blender_recipe(args.archetype, out_py, str(glb_path), args.seed)
        print(f"EMITTED BLENDER RECIPE ({args.archetype}) -> {out_py}")
        if args.run:
            blender = shutil.which("blender")
            if not blender:
                print("BLENDER RUN SKIPPED: `blender` CLI not found on PATH", file=sys.stderr)
                return 1
            res = subprocess.run([blender, "--background", "--python", str(out_py)], check=False)
            return res.returncode
        return 0

    if args.cmd == "inspect":
        info = inspect_glb(Path(args.glb).expanduser().resolve())
        ok = info["triangles"] <= args.max_tris and info["meshes"] > 0
        print(json.dumps({**info, "max_tris": args.max_tris, "budget_ok": ok}, indent=2))
        return 0 if ok else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())

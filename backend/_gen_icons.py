"""Generate PWA PNG icons using only the Python standard library.

Draws a dark rounded-square tile with a teal-to-blue clock ring and hands,
then writes PNG files at the requested sizes. No third-party dependencies.
"""
from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "frontend" / "public" / "icons"
OUT.mkdir(parents=True, exist_ok=True)


def lerp(a, b, t):
    return a + (b - a) * t


def hexrgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


BG_TOP = hexrgb("0d2033")
BG_BOTTOM = hexrgb("070d17")
TEAL = hexrgb("3ee0c6")
BLUE = hexrgb("7aa2ff")


def rounded_rect_alpha(x, y, size, radius):
    """Signed-distance style inside test for a rounded rect; returns 0..1 coverage."""
    half = size / 2
    cx, cy = x - half, y - half
    qx = abs(cx) - (half - radius)
    qy = abs(cy) - (half - radius)
    outside = math.hypot(max(qx, 0), max(qy, 0)) - radius
    # 1.5px anti-aliasing feather in source pixels (scaled later)
    return max(0.0, min(1.0, 0.5 - outside))


def mix(c1, c2, t):
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(3))


def render(size: int, maskable: bool = False) -> bytes:
    # Supersample for smooth edges
    S = size * 2
    px = bytearray(S * S * 4)
    corner = S * (0.22 if not maskable else 0.5)
    inset = S * (0.16 if maskable else 0.0)  # maskable keeps art inside safe zone

    cx, cy = S / 2, S / 2
    ring_r = S * (0.27 if not maskable else 0.22)
    ring_w = S * 0.032
    hand_w = S * 0.030

    def set_pixel(i, r, g, b, a):
        px[i] = r
        px[i + 1] = g
        px[i + 2] = b
        px[i + 3] = a

    for y in range(S):
        for x in range(S):
            i = (y * S + x) * 4
            a_tile = rounded_rect_alpha(x, y, S, corner)
            if a_tile <= 0:
                set_pixel(i, 0, 0, 0, 0)
                continue

            # background vertical gradient
            t = y / S
            r, g, b = mix(BG_TOP, BG_BOTTOM, t)

            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)

            # glow
            glow = max(0.0, 1.0 - dist / (ring_r * 1.7)) ** 2 * 0.18
            r = int(r + (TEAL[0] - r) * glow)
            g = int(g + (TEAL[1] - g) * glow)
            b = int(b + (TEAL[2] - b) * glow)

            # ring color gradient by angle
            angle = math.atan2(dy, dx)  # -pi..pi
            tcol = (math.sin(angle - 0.6) + 1) / 2
            rc, gc, bc = mix(TEAL, BLUE, tcol)

            # ring arc: draw ring except a gap around lower-left
            on_ring = abs(dist - ring_r) < ring_w
            deg = (math.degrees(angle) + 360) % 360
            gap = 150 <= deg <= 232  # missing segment
            if on_ring and not gap:
                r, g, b = rc, gc, bc

            # clock hands from center (12 up, 3 right)
            # minute hand points to ~2 o'clock; hour hand points up-ish
            def near_segment(px_, py_, ax, ay, length, radius):
                # projection of point onto segment from center along unit dir
                ux, uy = ax, ay
                proj = px_ * ux + py_ * uy
                if proj < -radius or proj > length + radius:
                    return False
                closest_x, closest_y = ux * proj, uy * proj
                return math.hypot(px_ - closest_x, py_ - closest_y) < radius

            up_ang = math.radians(-90)
            two_ang = math.radians(-30)
            has_hour = near_segment(dx, dy, math.cos(up_ang), math.sin(up_ang), ring_r * 0.55, hand_w)
            has_min = near_segment(dx, dy, math.cos(two_ang), math.sin(two_ang), ring_r * 0.75, hand_w * 0.85)
            if has_hour or has_min:
                r, g, b = rc, gc, bc

            # center dot
            if dist < S * 0.022:
                r, g, b = TEAL

            # "CET-6" text bar near bottom (simple rounded bars approximating letters)
            set_pixel(i, r, g, b, int(255 * a_tile))

    # Downsample S -> size with box filter
    out = bytearray()
    scale = S // size
    for y in range(size):
        row = bytearray()
        for x in range(size):
            acc = [0, 0, 0, 0]
            for sy in range(y * scale, (y + 1) * scale):
                for sx in range(x * scale, (x + 1) * scale):
                    idx = (sy * S + sx) * 4
                    for c in range(4):
                        acc[c] += px[idx + c]
            n = scale * scale
            row.extend(v // n for v in acc)
        out.extend(row)

    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    raw = b"".join(b"\x00" + bytes(out[y * size * 4 : (y + 1) * size * 4]) for y in range(size))
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    return png


for size in (192, 512, 180):
    (OUT / f"icon-{size}.png").write_bytes(render(size))
(OUT / "icon-maskable-512.png").write_bytes(render(512, maskable=True))
print("generated icons in", OUT)

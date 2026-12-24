#!/usr/bin/env python3
"""Wordless cat crime scene: proud cat, overturned flowerpot, muddy paw trail.

Draws one 1024x1024 comic illustration with PIL (supersampled 2x) and
writes /output/entry.png. No text anywhere in the picture.
"""
import math
import os
import random
import shutil
import sys

S = 2  # supersample factor
W = 1024
MAX_BYTES = 1_048_576  # shipped entry.png must stay at or under 1 MiB

INK = (74, 44, 32)
WALL = (250, 231, 199)
WALL_SHADE = (243, 214, 172)
FLOOR = (196, 138, 92)
FLOOR_DARK = (170, 112, 70)
RUG = (63, 143, 140)
RUG_DARK = (48, 116, 114)
CAT = (244, 145, 58)
CAT_LIGHT = (255, 196, 120)
CAT_CREAM = (255, 238, 205)
CAT_DARK = (205, 102, 34)
POT = (198, 96, 58)
POT_DARK = (158, 68, 40)
POT_LIGHT = (224, 130, 84)
SOIL = (96, 62, 40)
SOIL_DARK = (70, 44, 28)
LEAF = (74, 150, 74)
LEAF_DARK = (52, 116, 58)
FLOWER = (244, 114, 158)
FLOWER_CORE = (255, 209, 84)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def ellipse(d, cx, cy, rx, ry, fill, outline=None, width=1):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
              fill=fill, outline=outline, width=sc(width) if outline else 1)


def poly(d, seq, fill, outline=INK, width=6):
    d.polygon(pts(seq), fill=fill)
    if outline:
        d.line(pts(seq + [seq[0]]), fill=outline, width=sc(width), joint="curve")


def thick_line(d, seq, fill, width):
    d.line(pts(seq), fill=fill, width=sc(width), joint="curve")
    for x, y in (seq[0], seq[-1]):
        ellipse(d, x, y, width / 2, width / 2, fill)


def arc_line(d, cx, cy, rx, ry, start, end, fill, width):
    d.arc(box(cx - rx, cy - ry, cx + rx, cy + ry), start, end,
          fill=fill, width=sc(width))


def leaf(d, cx, cy, length, width, angle_deg, fill=LEAF):
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    tip = (cx + ux * length / 2, cy + uy * length / 2)
    base = (cx - ux * length / 2, cy - uy * length / 2)
    side1 = (cx + vx * width / 2, cy + vy * width / 2)
    side2 = (cx - vx * width / 2, cy - vy * width / 2)
    # quadratic-ish leaf via sampled bezier edges
    shape = []
    for t in [i / 10 for i in range(11)]:
        shape.append(((1 - t) ** 2 * base[0] + 2 * (1 - t) * t * side1[0] + t * t * tip[0],
                      (1 - t) ** 2 * base[1] + 2 * (1 - t) * t * side1[1] + t * t * tip[1]))
    for t in [i / 10 for i in range(11)]:
        shape.append(((1 - t) ** 2 * tip[0] + 2 * (1 - t) * t * side2[0] + t * t * base[0],
                      (1 - t) ** 2 * tip[1] + 2 * (1 - t) * t * side2[1] + t * t * base[1]))
    poly(d, shape, fill, outline=LEAF_DARK, width=4)
    thick_line(d, [base, tip], LEAF_DARK, 3)


def flower(d, cx, cy, r, petal=FLOWER):
    for k in range(5):
        a = math.radians(k * 72 - 90)
        ellipse(d, cx + math.cos(a) * r * 0.85, cy + math.sin(a) * r * 0.85,
                r * 0.72, r * 0.72, petal, outline=INK, width=4)
    ellipse(d, cx, cy, r * 0.55, r * 0.55, FLOWER_CORE, outline=INK, width=4)


def pawprint(img, cx, cy, size, angle_deg, colour=SOIL_DARK):
    from PIL import Image, ImageDraw
    layer = Image.new("RGBA", (sc(size * 3), sc(size * 3)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = size * 1.5
    ellipse(d, c, c + size * 0.35, size * 0.62, size * 0.5, colour + (235,))
    for dx, dy in ((-0.72, -0.35), (-0.25, -0.62), (0.25, -0.62), (0.72, -0.35)):
        ellipse(d, c + dx * size, c + dy * size, size * 0.26, size * 0.34,
                colour + (235,))
    layer = layer.rotate(angle_deg, resample=Image.BICUBIC, expand=False)
    img.paste(layer, (int(sc(cx - size * 1.5)), int(sc(cy - size * 1.5))), layer)


def draw():
    from PIL import Image, ImageDraw
    rng = random.Random(20261223)
    img = Image.new("RGB", (sc(W), sc(W)), WALL)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- room: wall, tilted empty picture frame, floor, rug ----
    d.rectangle(box(0, 0, W, 640), fill=WALL)
    d.rectangle(box(0, 560, W, 640), fill=WALL_SHADE)          # wainscot band
    d.rectangle(box(0, 632, W, 652), fill=(255, 246, 226))     # baseboard
    d.line(pts([(0, 632), (W, 632)]), fill=INK, width=sc(5))
    d.rectangle(box(0, 652, W, W), fill=FLOOR)
    for i, y in enumerate((712, 782, 862, 952)):
        d.line(pts([(0, y), (W, y)]), fill=FLOOR_DARK, width=sc(5))
    for x, y in ((180, 712), (620, 782), (300, 862), (820, 862), (520, 952)):
        d.line(pts([(x, y), (x, y + 62)]), fill=FLOOR_DARK, width=sc(5))
    # sun patch on the wall
    poly(d, [(700, 0), (1024, 0), (1024, 330), (860, 470), (700, 300)],
         (255, 242, 205, 120), outline=None)
    # picture frame knocked askew (no lettering, just a hill + sun doodle)
    frame = Image.new("RGBA", (sc(330), sc(260)), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle(box(8, 8, 322, 252), radius=sc(10),
                         fill=(168, 104, 62), outline=INK, width=sc(7))
    fd.rectangle(box(34, 34, 296, 226), fill=(196, 228, 232))
    ellipse(fd, 238, 82, 30, 30, FLOWER_CORE, outline=INK, width=4)
    poly(fd, [(34, 226), (130, 130), (210, 226)], LEAF, outline=LEAF_DARK, width=4)
    poly(fd, [(150, 226), (238, 148), (296, 226)], LEAF_DARK, outline=LEAF_DARK, width=4)
    frame = frame.rotate(9, resample=Image.BICUBIC, expand=True)
    img.paste(frame, (sc(58), sc(52)), frame)
    d = ImageDraw.Draw(img, "RGBA")

    # rug under the whole scene
    ellipse(d, 540, 858, 470, 138, RUG, outline=RUG_DARK, width=8)
    ellipse(d, 540, 858, 408, 106, None, outline=(255, 255, 255, 90), width=6)

    # ---- soil spill (under pot and paw trail) ----
    for cx, cy, rx, ry in ((392, 742, 150, 58), (470, 782, 130, 48),
                           (330, 782, 120, 44), (540, 818, 96, 36)):
        ellipse(d, cx, cy, rx, ry, SOIL)
    for _ in range(90):
        x = rng.gauss(420, 130)
        y = rng.gauss(772, 42)
        r = rng.uniform(3, 9)
        ellipse(d, x, y, r, r * 0.7, SOIL_DARK if rng.random() < 0.6 else (128, 90, 58))

    # ---- overturned flowerpot, mouth facing the cat ----
    # body: base at left, flaring to the rim at right
    poly(d, [(150, 586), (352, 548), (352, 752), (150, 716)], POT, width=7)
    poly(d, [(150, 586), (352, 548), (352, 616), (150, 644)], POT_LIGHT, outline=None)
    poly(d, [(150, 676), (352, 690), (352, 752), (150, 716)], POT_DARK, outline=None)
    ellipse(d, 150, 651, 26, 65, POT_DARK, outline=INK, width=6)      # base
    ellipse(d, 356, 650, 46, 108, POT_LIGHT, outline=INK, width=7)    # rim
    ellipse(d, 362, 650, 30, 88, SOIL_DARK, outline=INK, width=5)     # soil mouth
    # crack + shards
    thick_line(d, [(202, 606), (224, 634), (208, 660), (232, 692)], POT_DARK, 4)
    thick_line(d, [(224, 634), (252, 626)], POT_DARK, 4)
    poly(d, [(120, 800), (176, 776), (188, 822)], POT, width=5)
    poly(d, [(236, 838), (282, 812), (292, 852)], POT_LIGHT, width=5)
    poly(d, [(96, 742), (140, 728), (142, 766)], POT_DARK, width=5)

    # ---- the plant, sprawled out of the pot onto the floor ----
    for seq in ([(368, 640), (440, 700), (520, 724)],
                [(368, 676), (452, 748), (548, 768)],
                [(360, 606), (428, 648), (496, 656)]):
        thick_line(d, seq, LEAF_DARK, 9)
    leaf(d, 520, 716, 120, 52, -18)
    leaf(d, 556, 776, 116, 50, 22)
    leaf(d, 500, 648, 108, 48, -38)
    leaf(d, 452, 806, 96, 44, 34)
    leaf(d, 428, 612, 88, 40, -64)
    flower(d, 572, 742, 28)
    flower(d, 468, 700, 24)

    # ---- muddy paw trail: soil -> cat (the evidence) ----
    pawprint(img, 356, 884, 30, -52)
    pawprint(img, 440, 924, 31, -30)
    pawprint(img, 522, 894, 32, -54)
    pawprint(img, 588, 932, 32, -28)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- the cat: sitting tall, chin up, utterly innocent ----
    cx = 712
    # tail curling round the front, striped, tip flicked up
    tail = [(826, 884), (912, 880), (950, 824), (940, 752)]
    thick_line(d, tail, INK, 66)
    thick_line(d, tail, CAT, 56)
    for x, y in ((916, 872), (946, 806)):
        ellipse(d, x, y, 27, 15, CAT_DARK)
    ellipse(d, 938, 736, 29, 33, CAT_LIGHT, outline=INK, width=5)

    # haunches + chest
    ellipse(d, cx, 792, 196, 142, CAT, outline=INK, width=7)
    ellipse(d, cx, 640, 150, 176, CAT, outline=INK, width=7)
    ellipse(d, cx, 676, 96, 138, CAT_CREAM)                    # cream bib
    for dx in (-168, 168):                                     # haunch stripes
        arc_line(d, cx + dx, 780, 44, 84, 300 if dx < 0 else 160,
                 60 if dx < 0 else 20, CAT_DARK, 13)
    # front legs straight down, paws together like a statue
    for dx in (-52, 52):
        d.rounded_rectangle(box(cx + dx - 34, 700, cx + dx + 34, 884),
                            radius=sc(32), fill=CAT, outline=INK, width=sc(6))
    ellipse(d, cx - 52, 892, 52, 30, CAT_LIGHT, outline=INK, width=6)
    ellipse(d, cx + 52, 892, 52, 30, CAT_LIGHT, outline=INK, width=6)
    # ONE muddy paw: brown sole + toes, matching the trail
    ellipse(d, cx - 52, 896, 40, 22, SOIL)
    for dx in (-26, 0, 26):
        ellipse(d, cx - 52 + dx, 876, 11, 13, SOIL_DARK)
    for dx in (-20, 20):                                       # toe lines, clean paw
        thick_line(d, [(cx + 52 + dx, 876), (cx + 52 + dx, 902)], INK, 4)
    # chest stripes
    for y in (586, 626):
        arc_line(d, cx, y, 66, 30, 25, 155, CAT_DARK, 11)

    # head, lifted high
    hy = 392
    poly(d, [(cx - 128, hy - 66), (cx - 148, hy - 196), (cx - 38, hy - 128)],
         CAT, width=7)                                          # left ear
    poly(d, [(cx + 128, hy - 66), (cx + 148, hy - 196), (cx + 38, hy - 128)],
         CAT, width=7)                                          # right ear
    poly(d, [(cx - 112, hy - 92), (cx - 124, hy - 168), (cx - 62, hy - 118)],
         (250, 168, 168), outline=None)
    poly(d, [(cx + 112, hy - 92), (cx + 124, hy - 168), (cx + 62, hy - 118)],
         (250, 168, 168), outline=None)
    ellipse(d, cx, hy, 158, 140, CAT, outline=INK, width=7)
    ellipse(d, cx, hy + 66, 104, 72, CAT_CREAM)                 # muzzle/chin
    for dx in (-52, 0, 52):                                     # forehead stripes
        thick_line(d, [(cx + dx, hy - 132), (cx + dx, hy - 88)], CAT_DARK, 13)
    for dx, a0, a1 in ((-128, 150, 215), (128, -35, 30)):       # cheek stripes
        arc_line(d, cx + dx, hy + 18, 40, 58, a0, a1, CAT_DARK, 11)
    # wide innocent eyes, pupils glancing AWAY from the mess (to the right)
    for dx in (-62, 62):
        ellipse(d, cx + dx, hy - 16, 34, 40, (255, 255, 255), outline=INK, width=6)
        ellipse(d, cx + dx + 15, hy - 30, 15, 19, INK)
        ellipse(d, cx + dx + 20, hy - 38, 5, 6, (255, 255, 255))
    # tiny raised brows of innocence, clear of the forehead stripes
    arc_line(d, cx - 62, hy - 72, 36, 22, 205, 335, INK, 8)
    arc_line(d, cx + 62, hy - 72, 36, 22, 205, 335, INK, 8)
    # nose + smug little mouth
    poly(d, [(cx - 17, hy + 34), (cx + 17, hy + 34), (cx, hy + 56)],
         (238, 110, 130), width=4)
    arc_line(d, cx - 22, hy + 52, 24, 18, 15, 150, INK, 7)
    arc_line(d, cx + 22, hy + 52, 24, 18, 30, 165, INK, 7)
    # whiskers
    for sgn in (-1, 1):
        for dy, tilt in ((-6, -16), (16, 2), (38, 20)):
            thick_line(d, [(cx + sgn * 92, hy + 34 + dy),
                           (cx + sgn * 196, hy + 34 + dy + tilt)], INK, 5)
    # a flower from the pot, worn like a crown -- caught red-pawed
    flower(d, cx + 96, hy - 128, 34)
    leaf(d, cx + 52, hy - 148, 74, 34, -32)
    # soil smudge on one cheek
    ellipse(d, cx - 118, hy + 88, 20, 12, (140, 96, 60, 165))
    ellipse(d, cx - 98, hy + 104, 12, 8, (140, 96, 60, 145))

    return img.resize((W, W), Image.LANCZOS)


def _validate_output(path, expected_size=(W, W)):
    """Return the byte size of a valid entry.png, or raise a clear error.

    Checks the path itself, existence, non-empty/1 MiB size limits, and --
    when PIL is available -- that the file really is a PNG of the expected
    dimensions.  Without PIL the shipped picture is still size-checked.
    """
    if not isinstance(path, (str, os.PathLike)) or not os.fspath(path):
        raise ValueError(f"invalid output path: {path!r}")
    if not os.path.isfile(path):
        raise FileNotFoundError(f"entry.png not found: {path}")
    size = os.path.getsize(path)
    if size == 0:
        raise ValueError(f"entry.png is empty: {path}")
    if size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, over the {MAX_BYTES} limit")
    try:
        from PIL import Image
    except ImportError:
        return size
    with Image.open(path) as img:
        if img.format != "PNG":
            raise ValueError(f"entry.png is not a PNG (format={img.format!r})")
        if img.size != tuple(expected_size):
            raise ValueError(
                f"entry.png is {img.size[0]}x{img.size[1]}, "
                f"expected {expected_size[0]}x{expected_size[1]}")
        img.verify()
    return size


def _copy_output(source, target):
    """Copy source to target, creating parent dirs; no-op if same file."""
    for path in (source, target):
        if not isinstance(path, (str, os.PathLike)) or not os.fspath(path):
            raise ValueError(f"invalid copy path: {path!r}")
    if os.path.abspath(source) == os.path.abspath(target):
        return target
    parent = os.path.dirname(os.path.abspath(target))
    os.makedirs(parent, exist_ok=True)
    shutil.copyfile(source, target)
    if os.path.getsize(target) != os.path.getsize(source):
        raise OSError(f"copy to {target} is incomplete")
    return target


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if args:
        print(f"usage: {os.path.basename(__file__)}  (no arguments)",
              file=sys.stderr)
        return 2
    if not isinstance(W, int) or W <= 0 or not isinstance(S, int) or S <= 0:
        raise ValueError(f"invalid canvas settings: W={W!r}, S={S!r}")
    here = os.path.dirname(os.path.abspath(__file__))
    shipped = os.path.join(here, "entry.png")
    try:
        img = draw()
        if img.size != (W, W):
            raise ValueError(f"drawn image is {img.size}, expected {(W, W)}")
        img.save(shipped, optimize=True)
    except ImportError:
        pass  # fall through to the shipped picture, validated below
    # Validate before copying so a bad/oversized file is never published.
    size = _validate_output(shipped)
    try:
        _copy_output(shipped, "/output/entry.png")
    except OSError as primary_error:
        local = os.path.join(here, "output", "entry.png")
        try:
            _copy_output(shipped, local)
        except OSError as fallback_error:
            raise RuntimeError(
                f"could not copy entry.png to /output ({primary_error}) "
                f"or to {local} ({fallback_error})") from fallback_error
    print(f"entry.png {size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

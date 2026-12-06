"""Paint per-face images for GM Jeremy's Seventies Dice (70s retro / brutalist).

Uses the standard Dice So Nice! meshes (tools/dsn-meshes.json, extracted with
extract_dsn_meshes.py): each face pixel maps to a 3D point, so the brown enamel
background varies smoothly across edges. Each face gets a cream bezel, 70s art
(rainbow arcs, arches, suns, cream blocks, a brutalist building) and a centred
cream serif number with a dark halo so it stays readable.
"""
import json, math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
MESHES = json.load(open(os.path.join(HERE, "dsn-meshes.json")))
FONT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
T, SS = 256, 3
W = T * SS
CREAM, GOLD, ORANGE, RED, RUST, BROWN = (236, 214, 168), (240, 170, 50), (232, 110, 30), (196, 70, 32), (140, 50, 26), (78, 36, 24)
BANDS = [CREAM, GOLD, ORANGE, RED, RUST]
SUN = (226, 92, 28)

LABELS = {
    "d6":   [str(i) for i in range(1, 7)],
    "d8":   [str(i) for i in range(1, 9)],
    "d10":  [str(i) for i in range(1, 10)] + ["0"],
    "d12":  [str(i) for i in range(1, 13)],
    "d20":  [str(i) for i in range(1, 21)],
    "d100": ["10", "20", "30", "40", "50", "60", "70", "80", "90", "00"],
}
MESH_OF = {"d100": "d10"}
DOTTED = {"d8", "d10", "d12", "d20"}

def rand_dir(rng):
    z = rng.uniform(-1, 1); a = rng.uniform(0, 2 * math.pi); r = math.sqrt(1 - z * z)
    return np.array([r * math.cos(a), r * math.sin(a), z])

def design(seed):
    rng = random.Random(seed)
    return [(rand_dir(rng) * rng.uniform(3, 9), rng.uniform(0, 6.3)) for _ in range(8)], [(rand_dir(rng), rng.uniform(0.005, 0.011)) for _ in range(120)]

def paint_3d(P, d):
    waves, flecks = d
    U = P / np.linalg.norm(P, axis=-1, keepdims=True)
    n = sum(np.sin(U @ k + ph) for k, ph in waves) / len(waves)
    rgb = np.array([62, 30, 20], float) + np.array([18, 8, 5]) * n[..., None]       # brown enamel with soft variation
    for s, r in flecks:                                                             # paper/enamel flecks
        rgb[np.linalg.norm(U - s, axis=-1) < r] += 14
    return rgb

def bands_arc(dr, ox, oy, r0, step, start, end):
    """Concentric arc bands (70s rainbow) around (ox, oy)."""
    for i, c in enumerate(BANDS):
        R = r0 + (len(BANDS) - i) * step
        dr.pieslice([ox - R, oy - R, ox + R, oy + R], start, end, fill=c)
    dr.pieslice([ox - r0, oy - r0, ox + r0, oy + r0], start, end, fill=BROWN)

def building(dr, cx, by, s):
    """Brutalist building: stacked cantilevered concrete slabs on piers."""
    conc, shade = (222, 206, 176), (150, 132, 110)
    slabs = [(-0.9, 0.0, 0.6, 0.18), (-0.5, 0.25, 0.85, 0.16), (-0.75, 0.48, 0.45, 0.15), (0.05, 0.62, 0.35, 0.3)]
    for x, y, w, h in slabs:
        dr.rectangle([cx + x * s, by - (y + h) * s, cx + (x + w * 1.6) * s, by - y * s], fill=conc, outline=shade, width=max(1, int(s * 0.02)))
        dr.rectangle([cx + x * s, by - y * s - h * s * 0.3, cx + (x + w * 1.6) * s, by - y * s], fill=shade)
    for px in (-0.7, -0.35, 0.0, 0.35, 0.7):
        dr.rectangle([cx + px * s - s * 0.03, by - 0.0 * s, cx + px * s + s * 0.03, by + s * 0.18], fill=conc)

def art(dr, kind, cx, cy, r, corners, rng):
    """Art anchored to the face's real corners/edges (corners in tile pixels)."""
    n = len(corners); i = rng.randrange(n)
    vx, vy = corners[i]                                   # a corner of the face
    ax, ay = corners[(i + 1) % n]
    mx, my = (vx + ax) / 2, (vy + ay) / 2                  # midpoint of an edge
    ang_c = math.degrees(math.atan2(cy - vy, cx - vx))     # direction from corner into the face
    ang_e = math.degrees(math.atan2(cy - my, cx - mx))     # direction from edge into the face
    if kind == "arc_corner":
        bands_arc(dr, vx, vy, r * 0.3, r * 0.17, ang_c - 70, ang_c + 70)
    elif kind == "arch":
        bands_arc(dr, mx, my, r * 0.18, r * 0.13, ang_e - 90, ang_e + 90)
    elif kind == "sun":
        sx, sy = cx + (vx - cx) * 0.5, cy + (vy - cy) * 0.5
        dr.ellipse([sx - r * 0.42, sy - r * 0.42, sx + r * 0.42, sy + r * 0.42], fill=SUN)
    elif kind == "building":
        sx, sy = cx + (mx - cx) * 0.45, cy + (my - cy) * 0.45
        dr.ellipse([sx - r * 0.45, sy - r * 0.45, sx + r * 0.45, sy + r * 0.45], fill=SUN)
        if my > cy:                                        # building stands on the lower edge
            building(dr, sx - r * 0.05, my - r * 0.12, r * 0.4)
    elif kind == "block":
        sx, sy = cx + (vx - cx) * 0.55, cy + (vy - cy) * 0.55
        dr.rectangle([sx - r * 0.28, sy - r * 0.28, sx + r * 0.28, sy + r * 0.28], fill=CREAM)
        ox, oy = corners[(i + 2) % n]
        tx, ty = cx + (ox - cx) * 0.5, cy + (oy - cy) * 0.5
        dr.ellipse([tx - r * 0.32, ty - r * 0.32, tx + r * 0.32, ty + r * 0.32], fill=SUN)
    elif kind == "stripes":                                # bands running along one edge
        ex, ey = ax - vx, ay - vy; L = math.hypot(ex, ey); ex, ey = ex / L, ey / L
        nx, ny = (cx - mx), (cy - my); nl = math.hypot(nx, ny); nx, ny = nx / nl, ny / nl
        for k, c in enumerate(BANDS):
            o0, o1 = k * r * 0.11, (k + 1) * r * 0.11
            dr.polygon([(vx - ex * L + nx * o0, vy - ey * L + ny * o0), (ax + ex * L + nx * o0, ay + ey * L + ny * o0),
                        (ax + ex * L + nx * o1, ay + ey * L + ny * o1), (vx - ex * L + nx * o1, vy - ey * L + ny * o1)], fill=c)

def face_corners(px, py, cx, cy):
    """Face corner points: the convex hull of the face's vertices, in order."""
    pts = np.c_[px, py]; ang = np.arctan2(pts[:, 1] - cy, pts[:, 0] - cx)
    pts = pts[np.argsort(ang)]
    keep = []
    for k in range(len(pts)):                              # drop near-duplicate and collinear points
        a, b, c = pts[k - 1], pts[k], pts[(k + 1) % len(pts)]
        cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if np.linalg.norm(b - a) > 2 and abs(cross) > 1e-3 * np.linalg.norm(b - a) * np.linalg.norm(c - b): keep.append((float(b[0]), float(b[1])))
    return keep

def gold_rim_text(img, x, y, text, size):
    """Cream serif numeral with a dark halo and rim so it reads over any art."""
    f = ImageFont.truetype(FONT, int(size))
    rim = max(3, int(size * 0.09))
    mask = Image.new("L", img.size, 0); ImageDraw.Draw(mask).text((x, y), text, font=f, fill=255, anchor="mm", stroke_width=rim, stroke_fill=255)
    halo = mask.filter(ImageFilter.MaxFilter(int(size * 0.12) | 1)).filter(ImageFilter.GaussianBlur(size * 0.12))
    img.paste((30, 12, 8), (0, 0), halo.point(lambda v: min(255, int(v * 0.95))))
    img.paste((150, 108, 50), (0, 0), mask)                                          # gold rim
    inner = Image.new("L", img.size, 0); ImageDraw.Draw(inner).text((x, y), text, font=f, fill=255, anchor="mm")
    img.paste((246, 228, 188), (0, 0), inner)                                        # cream face

def bezel(dr, px, py, cx, cy):
    pts = np.c_[px, py]; ang = np.arctan2(pts[:, 1] - cy, pts[:, 0] - cx); pts = pts[np.argsort(ang)]
    inset = [((x - cx) * 0.93 + cx, (y - cy) * 0.93 + cy) for x, y in pts]
    w = max(3, int(W * 0.011))
    dr.line(inset + [inset[0]], fill=(120, 84, 40), width=w * 2, joint="curve")
    dr.line(inset + [inset[0]], fill=(232, 204, 140), width=w, joint="curve")

ART = ["arc_corner", "arch", "sun", "building", "block", "stripes", "arc_corner", "none"]

def layout(n, mesh):
    edge = 1 if mesh == "d10" else 2
    total = n + edge; per = math.ceil(math.sqrt(total))
    ts = 2 ** math.ceil(math.log2(math.sqrt(total) * 256))
    return edge, per, 256 / ts

def build(die, seed):
    mesh = MESH_OF.get(die, die); m = MESHES[mesh]
    pos = np.array(m["pos"]).reshape(-1, 3); uv = np.array(m["uv"]).reshape(-1, 2)
    R = np.linalg.norm(pos, axis=1).max()
    labels = LABELS[die]; edge, per, tuv = layout(len(labels), mesh)
    d = design(seed); rng = random.Random(seed + 1)
    faces = {}
    for tri in m["tris"]:
        c = uv[tri].mean(0); col, row = int(c[0] // tuv), int(c[1] // tuv); k = row * per + col
        if k >= edge: faces.setdefault(k, set()).update(tri)
    os.makedirs(f"{OUT}/faces/{die}", exist_ok=True)
    arts = (ART * 4)[:len(labels)]; rng.shuffle(arts)
    for k, vids in sorted(faces.items()):
        vids = sorted(vids); col, row = k % per, k // per
        px = (uv[vids, 0] - col * tuv) / tuv * W; py = (uv[vids, 1] - row * tuv) / tuv * W
        M, *_ = np.linalg.lstsq(np.c_[px, py, np.ones(len(vids))], pos[vids], rcond=None)
        ys, xs = np.mgrid[0:W, 0:W] + 0.5
        P = (np.stack([xs, ys, np.ones_like(xs)], -1) @ M) / R
        img = Image.fromarray(np.clip(paint_3d(P, d), 0, 255).astype(np.uint8), "RGB"); dr = ImageDraw.Draw(img)
        cx, cy = float(px.mean()), float(py.mean())
        r = float(np.min(np.linalg.norm(np.c_[px, py] - [cx, cy], axis=1)))
        j = k - edge
        art(dr, arts[j], cx, cy, r, face_corners(px, py, cx, cy), rng)
        bezel(dr, px, py, cx, cy)
        label = labels[j]; text = label + ("." if die in DOTTED and label in ("6", "9") else "")
        size = r * (0.85 if len(label) == 1 else 0.66) * (1.25 if mesh == "d10" else 1.0)
        gold_rim_text(img, cx, cy, text, size)
        img.resize((T, T), Image.LANCZOS).save(f"{OUT}/faces/{die}/{label}.png")
    return len(faces)

def d4_texture():
    g = np.linspace(-0.6, 0.6, W); X, Y = np.meshgrid(g, g)
    img = Image.fromarray(np.clip(paint_3d(np.stack([X, Y, np.full_like(X, 0.8)], -1), design(707)), 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(img)
    bands_arc(dr, W * 0.36, W * 1.0, W * 0.05, W * 0.05, 180, 360); bands_arc(dr, W * 0.64, W * 1.0, W * 0.05, W * 0.05, 180, 360)
    img.resize((512, 512), Image.LANCZOS).save(f"{OUT}/textures/d4-pattern.png")

for i, die in enumerate(LABELS):
    print(die, build(die, 1970 + i * 5), "faces")
d4_texture()

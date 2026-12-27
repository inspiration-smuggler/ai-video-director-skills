"""《一笔点亮》light-point trajectory city film renderer (self-developed).

Anchor: a glowing point whose exit coordinate of shot i equals the entry
coordinate of shot i+1 (trajectory table driven, continuous by construction).
Dark stills only; "lighting up" = code warm-glow overlay + local lift.
Finale: light path traces the city-name glyph outlines (stroke-path
animation from font mask contour points ordered by nearest neighbour).

Config JSON:
{
  "city": "临沂", "slogan": "一笔一画，点亮临沂",
  "shots": [{"image": "...", "dur": 0.9,
             "entry": [0.05, 0.25], "landmark": [0.5, 0.55],
             "exit": [0.95, 0.30]}, ...],   // coords normalized 0..1
  "finale_dur": 4.0
}
Continuity rule: shots[i].exit must equal shots[i+1].entry (checked).
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import W, H, FPS, font, SERIF, ease, lerp, cover, encode

WARM = (255, 190, 96)


def bezier(p0, p1, p2, t):
    u = 1 - t
    return (u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
            u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1])


def glow_sprite(radius=90):
    size = radius * 2
    yy, xx = np.mgrid[0:size, 0:size]
    dist = np.sqrt((xx - radius) ** 2 + (yy - radius) ** 2) / radius
    alpha = np.clip(1 - dist, 0, 1) ** 2.2
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = WARM
    rgba[..., 3] = (alpha * 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


GLOW = glow_sprite(110)
CORE = glow_sprite(34)


def paste_glow(img, cx, cy, scale=1.0, strength=1.0):
    for sprite, s in ((GLOW, scale), (CORE, scale)):
        nw = max(2, int(sprite.width * s))
        sp = sprite.resize((nw, nw), Image.BILINEAR)
        if strength < 1:
            a = sp.split()[3].point(lambda v: int(v * strength))
            sp.putalpha(a)
        img.paste(sp, (int(cx - nw / 2), int(cy - nw / 2)), sp)
    return img


def warm_lift(img, cx, cy, radius, amount):
    """Radial warm lift around landmark: brighten + warm-shift, amount 0..1."""
    if amount <= 0:
        return img
    arr = np.asarray(img).astype(np.float64)
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / radius
    mask = np.clip(1 - dist, 0, 1) ** 1.6 * amount
    warm = np.array([255, 196, 110], dtype=np.float64)
    arr = arr * (1 - mask[..., None] * 0.55) + warm * (mask[..., None] * 0.55)
    arr *= (1 + mask[..., None] * 0.35)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def glyph_contour_points(text, size=420):
    """Ordered contour points of text glyphs (for light-path tracing)."""
    f = font(SERIF, size)
    probe = Image.new("L", (W, 700), 0)
    d = ImageDraw.Draw(probe)
    tw = d.textlength(text, font=f)
    d.text(((W - tw) / 2, 60), text, font=f, fill=255)
    mask = np.asarray(probe) > 80
    edge = mask & ~np.roll(mask, 1, 0) | mask & ~np.roll(mask, -1, 0) \
        | mask & ~np.roll(mask, 1, 1) | mask & ~np.roll(mask, -1, 1)
    ys, xs = np.nonzero(edge)
    pts = list(zip(xs[::3].tolist(), ys[::3].tolist()))
    # greedy nearest-neighbour ordering (start at leftmost)
    pts.sort()
    ordered = [pts.pop(0)]
    while pts:
        lx, ly = ordered[-1]
        j = min(range(len(pts)), key=lambda i: (pts[i][0] - lx) ** 2 + (pts[i][1] - ly) ** 2)
        ordered.append(pts.pop(j))
    return ordered, int(tw)


def render_frames(cfg, images):
    shots = cfg["shots"]
    for si, shot in enumerate(shots):
        dur = shot["dur"]; n = max(1, round(dur * FPS))
        entry = (shot["entry"][0] * W, shot["entry"][1] * H)
        land = (shot["landmark"][0] * W, shot["landmark"][1] * H)
        exit_ = (shot["exit"][0] * W, shot["exit"][1] * H)
        ctrl1 = ((entry[0] + land[0]) / 2, min(entry[1], land[1]) - H * 0.10)
        ctrl2 = ((land[0] + exit_[0]) / 2, min(land[1], exit_[1]) - H * 0.10)
        trail = []
        for fi in range(n):
            t = fi / max(n - 1, 1)
            # phase A 0..0.55 fly entry->landmark; B 0.55..0.75 dwell+light;
            # phase C 0.75..1 fly landmark->exit
            if t < 0.55:
                pos = bezier(entry, ctrl1, land, ease(t / 0.55)); lit = 0.0
            elif t < 0.75:
                pos = land; lit = ease((t - 0.55) / 0.20)
            else:
                pos = bezier(land, ctrl2, exit_, ease((t - 0.75) / 0.25)); lit = 1.0
            img = cover(images[si], W, H, zoom=1.0 + 0.04 * ease(t))
            img = warm_lift(img, land[0], land[1], W * 0.52, lit)
            img = img.convert("RGBA")
            trail.append(pos); trail = trail[-16:]
            d = ImageDraw.Draw(img, "RGBA")
            for j in range(1, len(trail)):
                a = int(150 * j / len(trail))
                d.line([trail[j - 1], trail[j]], fill=WARM + (a,), width=5)
            pulse = 1.0 + 0.25 * math.sin(fi / FPS * 9)
            img = paste_glow(img, pos[0], pos[1], scale=pulse,
                             strength=1.0 if lit < 1 else 0.85)
            if 0 < lit < 1:  # burst ring at lighting moment
                r = 40 + 150 * lit
                d.ellipse([land[0] - r, land[1] - r, land[0] + r, land[1] + r],
                          outline=WARM + (int(110 * (1 - lit)),), width=5)
            yield img.convert("RGB")
    # finale: light path traces city name over darkened last image
    finale = cfg.get("finale_dur", 4.0); n = round(finale * FPS)
    pts, _ = glyph_contour_points(cfg["city"])
    y_off = int(H * 0.30)
    pts = [(x, y + y_off) for x, y in pts]
    base = cover(images[-1], W, H, zoom=1.05)
    base = Image.blend(base, Image.new("RGB", (W, H), (8, 12, 34)), 0.55)
    for fi in range(n):
        t = fi / max(n - 1, 1)
        img = base.convert("RGBA")
        draw_n = int(len(pts) * ease(min(1.0, t / 0.72)))
        d = ImageDraw.Draw(img, "RGBA")
        for j in range(1, draw_n):
            if math.dist(pts[j - 1], pts[j]) < 90:  # skip stroke jumps
                d.line([pts[j - 1], pts[j]], fill=WARM + (235,), width=7)
        if draw_n > 0:
            hx, hy = pts[min(draw_n, len(pts) - 1)]
            img = paste_glow(img, hx, hy, scale=1.15)
        if t > 0.72:  # slogan fade-in
            a = int(255 * ease((t - 0.72) / 0.28))
            slogan = cfg.get("slogan", "")
            if slogan:
                f_s = font(SERIF, 64)
                sw = d.textlength(slogan, font=f_s)
                d.text(((W - sw) / 2, y_off + 780), slogan, font=f_s,
                       fill=(246, 232, 204, a))
        yield img.convert("RGB")


def check_continuity(cfg):
    errs = []
    shots = cfg["shots"]
    for i in range(len(shots) - 1):
        e, nxt = shots[i]["exit"], shots[i + 1]["entry"]
        dist = math.hypot((e[0] - nxt[0]) * W, (e[1] - nxt[1]) * H)
        errs.append(round(dist, 1))
    return errs


def main(cfg_path, out_path, audio_path=None):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    errs = check_continuity(cfg)
    images = [Image.open(s["image"]).convert("RGB") for s in cfg["shots"]]
    n = encode(render_frames(cfg, images), out_path, audio_path)
    total = sum(s["dur"] for s in cfg["shots"]) + cfg.get("finale_dur", 4.0)
    print(json.dumps({"frames": n, "expected_dur": round(total, 2),
                      "continuity_err_px": errs}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)

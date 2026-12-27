"""《框中城》frame-locked city film renderer (self-developed).

Anchor: central rectangle frame drawn by code, pixel-locked at
left 10% / top 9% / width 80% / height 78% of 1080x1920
(grandeur revision 2026-12-14: 64% width read as small/petty).
Frame morphs between acts (wood window -> door -> gallery frame),
final act zooms through the frame to full screen + title card.

Config JSON:
{
  "city": "诸城", "slogan": "龙城潍水，千年诸城",
  "shots": [{"image": "path.jpg", "act": 0, "dur": 0.8}, ...],
  "title_dur": 3.0
}
act: 0 wood window, 1 door, 2 gallery, 3 zoom-through (last shot).
First shot of acts 1/2 morphs frame style over its first 0.35s.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import W, H, FPS, font, SERIF, SANS, ease, lerp, lerp_color, cover, encode

# pixel-locked frame rect (the anchor; never changes within a film)
FRAME = (round(W * 0.10), round(H * 0.09), round(W * 0.80), round(H * 0.78))
STYLES = [
    # wood window: warm brown, thick, lattice bars
    dict(color=(101, 67, 44), width=26, lattice=True, inner=(212, 175, 120)),
    # door: dark red-brown, thicker, studs
    dict(color=(88, 40, 34), width=34, lattice=False, inner=(196, 150, 96)),
    # gallery frame: near-black + gold inner line
    dict(color=(34, 30, 30), width=18, lattice=False, inner=(198, 164, 92)),
]


def style_at(act, morph_t):
    """Interpolated frame style; morph_t 0..1 from previous act style."""
    cur = STYLES[min(act, 2)]
    if morph_t >= 1 or act == 0:
        return cur
    prev = STYLES[act - 1]
    return dict(
        color=lerp_color(prev["color"], cur["color"], morph_t),
        width=lerp(prev["width"], cur["width"], morph_t),
        lattice=prev["lattice"] and morph_t < 0.5,
        inner=lerp_color(prev["inner"], cur["inner"], morph_t),
    )


def paper_bg():
    rng = np.random.default_rng(3)
    base = np.zeros((H, W, 3), dtype=np.float64)
    top = np.array([238, 228, 208]); bot = np.array([222, 206, 180])
    for y in range(H):
        base[y, :, :] = top + (bot - top) * (y / H)
    base += rng.normal(0, 3.5, (H, W, 1))
    # vignette
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
    base *= np.clip(1.12 - 0.38 * dist ** 2, 0.55, 1.0)[..., None]
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))


BG = None


def draw_frame(img, rect, style, city):
    x, y, w, h = rect
    d = ImageDraw.Draw(img, "RGBA")
    bw = style["width"]
    # drop shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x - bw + 10, y - bw + 16, x + w + bw + 10,
                                  y + h + bw + 16], fill=(60, 40, 20, 110))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    sh.filter(ImageFilter.GaussianBlur(14))).convert("RGB"),
              (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # border only (4 bars) — never fill the rect, inner scene must show
    d.rectangle([x - bw, y - bw, x + w + bw, y], fill=style["color"])
    d.rectangle([x - bw, y + h, x + w + bw, y + h + bw], fill=style["color"])
    d.rectangle([x - bw, y, x, y + h], fill=style["color"])
    d.rectangle([x + w, y, x + w + bw, y + h], fill=style["color"])
    d.rectangle([x - 5, y - 5, x + w + 5, y + h + 5], outline=style["inner"], width=5)
    if style["lattice"]:
        for fx in (1 / 3, 2 / 3):
            lx = x + w * fx
            d.line([(lx, y), (lx, y + h)], fill=style["color"], width=12)
        d.line([(x, y + h * 0.32), (x + w, y + h * 0.32)],
               fill=style["color"], width=12)
    # brand text on bottom frame edge
    if city and bw >= 16:
        f = font(SANS, 42)
        tw = d.textlength(city, font=f)
        d.text((x + w - tw - 14, y + h - 58), city, font=f,
               fill=(240, 228, 200, 235))
    return img


def render_frames(cfg, images):
    global BG
    if BG is None:
        BG = paper_bg()
    shots = cfg["shots"]
    title_dur = cfg.get("title_dur", 3.0)
    prev_act = None
    for si, shot in enumerate(shots):
        act, dur = shot["act"], shot["dur"]
        n = max(1, round(dur * FPS))
        morph = (prev_act is not None and act != prev_act and act < 3)
        for fi in range(n):
            t = fi / max(n - 1, 1)
            zoom = 1.0 + 0.05 * ease(t)
            if act == 3:
                # zoom through frame: rect grows to full screen
                k = ease(t)
                x = lerp(FRAME[0], 0, k); y = lerp(FRAME[1], 0, k)
                w = lerp(FRAME[2], W, k); h = lerp(FRAME[3], H, k)
                inner = cover(images[si], int(w), int(h), zoom=1.0 + 0.04 * k)
                frame_img = BG.copy()
                frame_img.paste(inner, (int(x), int(y)))
                if k < 0.92:
                    st = style_at(2, 1)
                    st = dict(st, width=st["width"] * (1 - k))
                    frame_img = draw_frame(frame_img, (x, y, w, h), st, "")
                yield frame_img
            else:
                mt = ease(min(1.0, (fi / FPS) / 0.35)) if morph else 1.0
                inner = cover(images[si], FRAME[2], FRAME[3], zoom=zoom)
                frame_img = BG.copy()
                frame_img.paste(inner, (FRAME[0], FRAME[1]))
                frame_img = draw_frame(frame_img, FRAME, style_at(act, mt),
                                       cfg.get("city", ""))
                yield frame_img
        prev_act = act
    # title card over last image, full screen, slow push + fade-in text
    n = round(title_dur * FPS)
    for fi in range(n):
        t = fi / max(n - 1, 1)
        img = cover(images[-1], W, H, zoom=1.04 + 0.03 * ease(t))
        d = ImageDraw.Draw(img, "RGBA")
        a = int(255 * ease(min(1.0, t / 0.35)))
        city, slogan = cfg["city"], cfg.get("slogan", "")
        f_big = font(SERIF, 300)
        tw = d.textlength(city, font=f_big)
        d.rectangle([0, H * 0.60, W, H * 0.60 + 470], fill=(20, 16, 12, int(a * 0.45)))
        d.text(((W - tw) / 2, H * 0.615), city, font=f_big, fill=(250, 242, 226, a))
        if slogan:
            f_s = font(SERIF, 62)
            sw = d.textlength(slogan, font=f_s)
            d.text(((W - sw) / 2, H * 0.615 + 350), slogan, font=f_s,
                   fill=(240, 226, 200, a))
        yield img


def main(cfg_path, out_path, audio_path=None):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    images = [Image.open(s["image"]).convert("RGB") for s in cfg["shots"]]
    n = encode(render_frames(cfg, images), out_path, audio_path)
    total = sum(s["dur"] for s in cfg["shots"]) + cfg.get("title_dur", 3.0)
    print(json.dumps({"frames": n, "expected_dur": round(total, 2),
                      "frame_rect": FRAME}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)

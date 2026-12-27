#!/usr/bin/env python3
"""圆弧锁弧与自检（自研实现，方法借鉴 zahT3/china MIT 仓库的锁弧思路）。

原理：把底图缩到分析尺寸，算上下相邻像素的颜色差作为边缘强度，
在抛物线族 y = c + t*u + s*u^2（u 为横向归一化坐标 -1..1）里搜索
沿线边缘强度最高的一条，即主体自身的弧；再解缩放+平移，
把弧顶放到画面 (50% 宽, 50.5% 高)，并保证弧在左右边缘的垂落量达标。

用法：
  python3 arc_lock.py check  plate.png [--hint crest_lo,crest_hi,sag_lo,sag_hi]
  python3 arc_lock.py frame  plate.png out.png [--sag 0.15] [--size 1920x1080]
  python3 arc_lock.py batch  plates_dir/ out_dir/   # 逐张自检+取景，输出 report.json 与 contact.jpg
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

LINE = 0.505          # 弧顶目标高度（画高比例）
AW, AH = 960, 540     # 分析尺寸
U = np.linspace(-0.97, 0.97, 97)
COLS = np.rint((U + 1) / 2 * (AW - 1)).astype(int)


def edge_map(img: Image.Image) -> np.ndarray:
    """上下 4px 颜色差 -> 边缘强度，每列按 99.5 分位归一化。"""
    small = img.convert("RGB").resize((AW, AH), Image.LANCZOS)
    a = np.asarray(small).astype(np.float32) / 255.0
    # 简单模糊抑制纹理噪声
    k = np.ones((3, 3), np.float32) / 9.0
    pad = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode="edge")
    blur = sum(pad[i:i + AH, j:j + AW] * k[i, j] for i in range(3) for j in range(3))
    g = np.linalg.norm(blur[4:] - blur[:-4], axis=2)
    g = np.pad(g, ((2, 2), (0, 0)))[:, COLS]
    g = g / np.maximum(np.percentile(g, 99.5, axis=0, keepdims=True), 0.03)
    return g


def detect(img: Image.Image, crest=(0.15, 0.85), sag=(-0.05, 0.60)):
    g = edge_map(img)
    C = np.arange(int(crest[0] * AH), int(crest[1] * AH))
    S = np.arange(int(sag[0] * AH), int(sag[1] * AH), 2)
    T = np.arange(-50, 51, 5)
    best = None
    cols_idx = np.arange(len(COLS))
    for c0 in range(0, len(C), 40):
        cc = C[c0:c0 + 40]
        Y = cc[:, None, None, None] + T[None, None, :, None] * U + S[None, :, None, None] * U ** 2
        Yi = np.clip(np.rint(Y).astype(int), 0, AH - 1)
        ok = (Y >= 0) & (Y < AH)
        sc = (np.minimum(g[Yi, cols_idx], 1.2) * ok).mean(-1) - 0.0004 * np.abs(T)[None, None, :]
        i = np.unravel_index(np.argmax(sc), sc.shape)
        if best is None or sc[i] > best[0]:
            best = (float(sc[i]), int(cc[i[0]]), int(S[i[1]]), int(T[i[2]]))
    score, c, s, t = best
    # 细化：粗曲线上下 6px 内逐列找峰值，稳健抛物线拟合 3 轮
    yy = c + t * U + s * U ** 2
    pts = []
    for j, y0 in enumerate(yy):
        lo, hi = int(max(0, y0 - 6)), int(min(AH - 1, y0 + 6))
        col = g[lo:hi + 1, j]
        if col.size < 3 or col.max() < 0.35:
            continue
        k = int(np.argmax(col))
        pts.append((U[j], lo + k, col[k]))
    if len(pts) < 12:
        return dict(c=c / AH, t=t / AH, s=s / AH, score=score, n=len(pts), resid=None)
    p = np.array(pts, dtype=np.float64)
    coef = None
    for _ in range(3):
        A = np.stack([np.ones(len(p)), p[:, 0], p[:, 0] ** 2], 1)
        w = p[:, 2]
        coef, *_ = np.linalg.lstsq(A * w[:, None], p[:, 1] * w, rcond=None)
        r = np.abs(A @ coef - p[:, 1])
        keep = r < max(1.5, np.percentile(r, 80))
        if keep.sum() < 12:
            break
        p = p[keep]
    resid = float(np.median(np.abs(np.stack([np.ones(len(p)), p[:, 0], p[:, 0] ** 2], 1) @ coef - p[:, 1]))) / AH
    c2, t2, s2 = (coef / AH).tolist()
    return dict(c=c2, t=t2, s=s2, score=score, n=int(len(p)), resid=resid)


def vertex(arc):
    u = float(np.clip(-arc["t"] / (2 * arc["s"]), -1, 1)) if arc["s"] > 1e-4 else 0.0
    return (u + 1) / 2, arc["c"] + arc["t"] * u + arc["s"] * u * u


def solve_framing(arc, pw, ph, W=1920, H=1080, sag_target=0.15, xv_target=0.5, smax=1.8):
    """解缩放与偏移：弧顶落 (xv_target*W, LINE*H)，边缘垂落约 sag_target*H，且铺满不露边。"""
    xv, yv = vertex(arc)
    k = arc["s"] * ph / (pw / 2) ** 2            # 抛物线曲率（plate px^-1）
    s_sag = k * W * W / (4 * sag_target * H) if k > 0 else 0
    X0, Y0 = xv_target * W, LINE * H
    px, py = xv * pw, yv * ph
    cover = max(X0 / max(px, 1), (W - X0) / max(pw - px, 1),
                Y0 / max(py, 1), (H - Y0) / max(ph - py, 1))
    scale = min(max(s_sag, cover * 1.003), smax * max(cover, 1e-6) if smax else 1e9)
    scale = max(scale, cover * 1.003)            # 铺满是硬约束
    return dict(scale=float(scale), off=(float(X0 - scale * px), float(Y0 - scale * py)),
                sag_screen=float(k * W * W / (4 * scale * H)) if k > 0 else 0.0,
                cover=float(cover), vertex=(float(xv), float(yv)))


def apply_framing(img: Image.Image, fr, W=1920, H=1080) -> Image.Image:
    pw, ph = img.size
    nw, nh = max(1, round(pw * fr["scale"])), max(1, round(ph * fr["scale"]))
    big = img.convert("RGB").resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H))
    canvas.paste(big, (round(fr["off"][0]), round(fr["off"][1])))
    return canvas


def upper_occupancy(img: Image.Image, arc) -> float:
    """弧线以上区域的边缘密度（上半幅应留一整片底色，越低越好）。"""
    g = edge_map(img)
    yy = (arc["c"] + arc["t"] * U + arc["s"] * U ** 2) * AH
    mask = np.arange(AH)[:, None] < (yy[None, :] - 8)
    return float((g[mask] > 0.5).mean()) if mask.any() else 0.0


def check_plate(path, hint=None):
    img = Image.open(path)
    kw = {}
    if hint:
        kw = dict(crest=(hint[0], hint[1]), sag=(hint[2], hint[3]))
    arc = detect(img, **kw)
    xv, yv = vertex(arc)
    fr = solve_framing(arc, *img.size)
    occ = upper_occupancy(img, arc)
    reasons = []
    if arc["score"] < 0.50:
        reasons.append(f"弧线边缘强度弱 score={arc['score']:.2f}<0.50，主体没有清晰的弧")
    if arc["n"] < 50:
        reasons.append(f"有效采样列少 n={arc['n']}<50，弧不连贯")
    if arc["resid"] is not None and arc["resid"] > 0.012:
        reasons.append(f"拟合残差大 resid={arc['resid']:.3f}>0.012，边缘锯齿/多线干扰")
    if not (0.25 <= xv <= 0.75):
        reasons.append(f"弧顶横向偏位 xv={xv:.2f}，不在画面中部")
    if arc["s"] < 0.02:
        reasons.append(f"弧太平 s={arc['s']:.3f}，剪点上接不住（近似直线）")
    if fr["scale"] / max(fr["cover"], 1e-6) > 1.8:
        reasons.append("为对齐需放大超过 1.8 倍，画质损失大，应换底图")
    if occ > 0.10:
        reasons.append(f"弧上区域杂物多 occupancy={occ:.2f}>0.10，上半幅应留底色")
    return dict(file=str(path), size=list(img.size), arc=arc, vertex=[xv, yv],
                framing=fr, upper_occupancy=occ,
                verdict="pass" if not reasons else "redraw", reasons=reasons)


def contact_sheet(items, out, cols=4, tw=480, th=270):
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 22)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, (img, label, arc) in enumerate(items):
        x, y = (i % cols) * tw, (i // cols) * (th + 22)
        t = img.convert("RGB").resize((tw, th), Image.LANCZOS)
        td = ImageDraw.Draw(t)
        if arc:
            pts = [( (u + 1) / 2 * tw, (arc["c"] + arc["t"] * u + arc["s"] * u * u) * th)
                   for u in np.linspace(-1, 1, 60)]
            td.line(pts, fill=(255, 220, 0), width=2)
            xv, yv = vertex(arc)
            td.ellipse([xv * tw - 5, yv * th - 5, xv * tw + 5, yv * th + 5], fill=(255, 0, 255))
        td.line([(0, LINE * th), (tw, LINE * th)], fill=(0, 220, 255), width=1)
        sheet.paste(t, (x, y))
        d.text((x + 6, y + th + 4), label, fill=(255, 255, 255))
    sheet.save(out, quality=88)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("plate"); p.add_argument("--hint")
    p = sub.add_parser("frame"); p.add_argument("plate"); p.add_argument("out")
    p.add_argument("--sag", type=float, default=0.15); p.add_argument("--size", default="1920x1080")
    p = sub.add_parser("batch"); p.add_argument("plates"); p.add_argument("outdir")
    p.add_argument("--sag", type=float, default=0.15)
    a = ap.parse_args()

    if a.cmd == "check":
        hint = [float(x) for x in a.hint.split(",")] if a.hint else None
        print(json.dumps(check_plate(a.plate, hint), ensure_ascii=False, indent=1))
    elif a.cmd == "frame":
        W, H = (int(x) for x in a.size.split("x"))
        img = Image.open(a.plate)
        arc = detect(img)
        fr = solve_framing(arc, *img.size, W, H, sag_target=a.sag)
        apply_framing(img, fr, W, H).save(a.out)
        print(json.dumps(dict(arc=arc, framing=fr), ensure_ascii=False, indent=1))
    elif a.cmd == "batch":
        src, dst = Path(a.plates), Path(a.outdir)
        dst.mkdir(parents=True, exist_ok=True)
        report, tiles = [], []
        for f in sorted(src.glob("*")):
            if f.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
                continue
            r = check_plate(f)
            img = Image.open(f)
            framed = apply_framing(img, solve_framing(r["arc"], *img.size, sag_target=a.sag))
            framed.save(dst / (f.stem + "_framed.png"))
            # 取景后再量一遍：弧顶应落在 LINE 附近
            arc2 = detect(framed)
            r["framed_vertex_y"] = vertex(arc2)[1]
            r["framed_crest_err_pct"] = abs(r["framed_vertex_y"] - LINE) * 100
            report.append(r)
            tiles.append((framed, f"{f.name} {r['verdict']} err={r['framed_crest_err_pct']:.2f}%", None))
        (dst / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
        if tiles:
            contact_sheet(tiles, dst / "contact.jpg")
        for r in report:
            print(f"{Path(r['file']).name}: {r['verdict']} score={r['arc']['score']:.2f} "
                  f"crest_err={r['framed_crest_err_pct']:.2f}% {'; '.join(r['reasons'])}")


if __name__ == "__main__":
    main()

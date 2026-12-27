#!/usr/bin/env python3
"""按剪辑表硬切合成 + 起/中/尾帧验收拼图（自研）。

剪辑表 JSON：[{"src": "framed/01.png 或 clip.mp4", "frames": 12,
                "kind": "still|video", "in_frame": 0, "title": "可选字幕"}, ...]
用法：
  python3 assemble.py cut.json out.mp4 [--fps 24] [--size 1920x1080] [--audio music.wav]
  python3 assemble.py cut.json out.mp4 --verify verify.jpg   # 额外出每镜起/中/尾拼图
"""
import argparse, json, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd[:6])}... failed:\n{r.stderr[-1500:]}")
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cut"); ap.add_argument("out")
    ap.add_argument("--fps", type=int, default=24); ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--audio"); ap.add_argument("--verify")
    a = ap.parse_args()
    W, H = (int(x) for x in a.size.split("x"))
    shots = json.loads(Path(a.cut).read_text())
    if isinstance(shots, dict):
        shots = shots["shots"]
    base = Path(a.cut).resolve().parent

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        parts = []
        for i, s in enumerate(shots):
            src = Path(s["src"])
            if not src.is_absolute():
                src = base / src
            part = td / f"part{i:03d}.mp4"
            vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={a.fps},format=yuv420p"
            if s.get("title"):
                txt = s["title"].replace("'", "").replace(":", " ")
                vf += (f",drawtext=text='{txt}':fontsize={H//14}:fontcolor=white:"
                       f"x=(w-text_w)/2:y=h*0.62:shadowcolor=black@0.6:shadowx=2:shadowy=2")
            if s.get("kind") == "video":
                start = s.get("in_frame", 0) / a.fps
                cmd = ["ffmpeg", "-y", "-ss", str(start), "-i", str(src),
                       "-frames:v", str(s["frames"]), "-vf", vf, "-an",
                       "-c:v", "libx264", "-crf", "16", str(part)]
            else:
                cmd = ["ffmpeg", "-y", "-loop", "1", "-i", str(src),
                       "-frames:v", str(s["frames"]), "-vf", vf, "-an",
                       "-c:v", "libx264", "-crf", "16", str(part)]
            run(cmd)
            parts.append(part)
        lst = td / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts))
        silent = td / "silent.mp4"
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
             "-c", "copy", str(silent)])
        if a.audio:
            run(["ffmpeg", "-y", "-i", str(silent), "-i", a.audio,
                 "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                 "-shortest", a.out])
        else:
            run(["ffmpeg", "-y", "-i", str(silent), "-c", "copy", a.out])

        if a.verify:
            # 每镜抽起/中/尾三帧拼图，查剪点两侧弧线与字幕撞字
            tiles = []
            frame_no = 0
            for i, s in enumerate(shots):
                for tag, off in (("in", 0), ("mid", s["frames"] // 2), ("out", s["frames"] - 1)):
                    f = td / f"v{i}_{tag}.png"
                    run(["ffmpeg", "-y", "-i", a.out, "-vf",
                         f"select='eq(n\\,{frame_no + off})',scale=320:180",
                         "-frames:v", "1", str(f)])
                    tiles.append((f, f"{i+1}{tag}"))
                frame_no += s["frames"]
            cols = 6
            rows = (len(tiles) + cols - 1) // cols
            sheet = Image.new("RGB", (cols * 320, rows * 198), (24, 24, 24))
            d = ImageDraw.Draw(sheet)
            for i, (f, label) in enumerate(tiles):
                x, y = (i % cols) * 320, (i // cols) * 198
                if f.exists():
                    sheet.paste(Image.open(f).convert("RGB"), (x, y))
                d.line([(x, y + 180 * 0.505), (x + 320, y + 180 * 0.505)], fill=(0, 220, 255))
                d.text((x + 4, y + 182), label, fill=(255, 255, 255))
            sheet.save(a.verify, quality=88)
    total = sum(s["frames"] for s in shots)
    print(f"done: {a.out} {len(shots)} shots {total} frames {total/a.fps:.2f}s @{a.fps}fps")


if __name__ == "__main__":
    main()

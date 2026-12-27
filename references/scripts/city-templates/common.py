"""Shared utilities for city film templates (框中城 / 一笔点亮).

Self-developed. Method references (no third-party code copied):
- zahT3/china (MIT): fixed-anchor + beat-cut pipeline idea.
- kangarooking/director-skills (MIT): travel-film workflow structure.
- Qing1AI/cultural-film-studio (custom restrictive license): workflow
  organization only; no code/text reused.
"""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SANS_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def font(path, size):
    return ImageFont.truetype(path, size)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    return tuple(int(round(lerp(a, b, t))) for a, b in zip(c1, c2))


def cover(img, w, h, zoom=1.0, cx=0.5, cy=0.5):
    """Resize-crop img to cover w x h, optional slow zoom around (cx, cy)."""
    scale = max(w / img.width, h / img.height) * zoom
    nw, nh = max(w, int(img.width * scale)), max(h, int(img.height * scale))
    im = img.resize((nw, nh), Image.LANCZOS)
    x = int(min(max(cx * nw - w / 2, 0), nw - w))
    y = int(min(max(cy * nh - h / 2, 0), nh - h))
    return im.crop((x, y, x + w, y + h))


def encode(frames, out_path, audio_path=None, fps=FPS):
    """frames: iterable of PIL Images (W x H). Pipe rawvideo into ffmpeg."""
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if audio_path:
        cmd += ["-i", audio_path, "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
            "-preset", "medium"]
    if audio_path:
        cmd += ["-c:a", "aac", "-b:a", "160k"]
    cmd += [out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    n = 0
    for fr in frames:
        proc.stdin.write(fr.convert("RGB").tobytes())
        n += 1
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed rc={proc.returncode}")
    return n


def synth_drum_track(path, duration, bpm=112, sr=44100, accent_every=4):
    """Synthesize a simple drum track (kick + hat) at exact BPM.

    Returns list of beat times (seconds). Used for sample films and for
    verifying beat-snap: ground truth is known by construction.
    """
    period = 60.0 / bpm
    beats = [round(i * period, 4) for i in range(int(duration / period) + 1)]
    audio = np.zeros(int(duration * sr), dtype=np.float64)
    rng = np.random.default_rng(7)
    for i, bt in enumerate(beats):
        start = int(bt * sr)
        # kick: pitch-dropping sine
        t = np.arange(int(0.22 * sr)) / sr
        freq = 140 * np.exp(-t * 18) + 48
        kick = np.sin(2 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 14)
        amp = 0.95 if i % accent_every == 0 else 0.62
        end = min(len(audio), start + len(kick))
        audio[start:end] += amp * kick[:end - start]
        # hat on offbeat
        hs = int((bt + period / 2) * sr)
        ht = np.arange(int(0.05 * sr)) / sr
        hat = rng.standard_normal(len(ht)) * np.exp(-ht * 90) * 0.16
        end = min(len(audio), hs + len(hat))
        if hs < len(audio):
            audio[hs:end] += hat[:end - hs]
    audio = np.clip(audio, -1, 1)
    pcm = (audio * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return beats


def detect_onsets(path, sr=44100):
    """Energy-envelope onset detection (self-developed, no librosa dep).

    Returns onset times in seconds. Good enough for percussive tracks;
    for real music verify against waveform (see SKILL.md boundary).
    """
    with wave.open(path, "rb") as wf:
        raw = wf.readframes(wf.getnframes())
        ch, sw = wf.getnchannels(), wf.getsampwidth()
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768
    if ch == 2:
        x = x.reshape(-1, 2).mean(axis=1)
    hop = 256
    n = len(x) // hop
    env = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1))
    flux = np.maximum(np.diff(env, prepend=0), 0)
    # peak picking with adaptive threshold + 180ms refractory
    onsets, last = [], -1.0
    win = int(0.5 * sr / hop)
    for i in range(1, n - 1):
        t = i * hop / sr
        local = flux[max(0, i - win):i + win]
        thr = local.mean() + 1.2 * local.std() + 0.01
        if flux[i] > thr and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1] \
                and t - last > 0.18:
            onsets.append(round(t, 4)); last = t
    return onsets


def snap_to_beats(cut_times, beats, max_err=0.08):
    """Snap each cut to nearest beat; return (snapped, errors_ms, ok_flags)."""
    snapped, errs, oks = [], [], []
    for c in cut_times:
        b = min(beats, key=lambda v: abs(v - c))
        err = abs(b - c)
        snapped.append(b); errs.append(round(err * 1000, 1))
        oks.append(err <= max_err)
    return snapped, errs, oks


def test_scene(seed, dark=False, label=""):
    """Program-generated test scene: gradient sky, sun/moon, layered
    mountains, building silhouettes, one centered subject tower.
    Stands in for AI-generated stills during pipeline tests."""
    rng = np.random.default_rng(seed)
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img, "RGBA")
    if dark:
        top, mid, bot = (10, 18, 48), (22, 38, 84), (16, 26, 58)
    else:
        top, mid, bot = (250, 214, 160), (246, 178, 128), (214, 138, 104)
    for y in range(H):
        t = y / H
        c = lerp_color(top, mid, t * 2) if t < 0.5 else lerp_color(mid, bot, t * 2 - 1)
        d.line([(0, y), (W, y)], fill=c)
    # sun / moon, centered slightly above middle
    sx, sy, sr_ = W // 2, int(H * 0.40), 120
    glow = (255, 226, 170, 90) if not dark else (200, 216, 255, 70)
    for r in range(sr_ * 3, sr_, -18):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=glow[:3] + (26,))
    d.ellipse([sx - sr_, sy - sr_, sx + sr_, sy + sr_],
              fill=(255, 238, 196) if not dark else (226, 234, 252))
    # mountain layers
    for layer, base in enumerate([0.58, 0.68, 0.78]):
        shade = [(150, 110, 96), (112, 82, 76), (76, 58, 60)][layer] if not dark \
            else [(34, 48, 92), (26, 38, 76), (18, 28, 58)][layer]
        pts = [(0, H)]
        for x in range(0, W + 60, 60):
            pts.append((x, int(H * base + rng.integers(-70, 70))))
        pts.append((W, H))
        d.polygon(pts, fill=shade)
    # centered subject tower (the "landmark")
    tx, tw, th = W // 2, 150, 520
    ty = int(H * 0.80) - th
    body = (92, 62, 58) if not dark else (24, 32, 64)
    d.rectangle([tx - tw // 2, ty, tx + tw // 2, ty + th], fill=body)
    for i in range(4):  # tiered roofs
        ry = ty + i * 120
        rw = tw // 2 + 70 - i * 12
        d.polygon([(tx - rw, ry + 46), (tx, ry - 26), (tx + rw, ry + 46)],
                  fill=(60, 40, 40) if not dark else (16, 22, 48))
    d.polygon([(tx - 16, ty - 130), (tx, ty - 210), (tx + 16, ty - 130)], fill=body)
    if dark:  # a few lit windows (pre-lighting state stays dim)
        for _ in range(10):
            wx = tx + int(rng.integers(-55, 55)); wy = ty + int(rng.integers(60, th - 40))
            d.rectangle([wx, wy, wx + 12, wy + 18], fill=(120, 96, 60))
    # foreground water/ground band
    d.rectangle([0, int(H * 0.86), W, H],
                fill=(120, 84, 72) if not dark else (12, 20, 44))
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    if label:
        d2 = ImageDraw.Draw(img)
        d2.text((36, H - 90), label, font=font(SANS, 34), fill=(255, 255, 255))
    return img

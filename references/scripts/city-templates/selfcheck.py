"""Executable self-checks for both templates (design-doc rules -> code).

Checks:
- subject_centroid(img): saliency centroid offset from center (<=12% pass)
- edge_margin(img): saliency mass in outer 8% band (no subject cut-off)
- dark_brightness(img): mean luminance of dark still (<=90 pass)
- light_contrast(before, after, cx, cy): landmark-zone luminance gain
- frame_lock(video, t): detect frame border columns in a rendered frame
  and compare with locked FRAME rect (pixel error)
- beat_snap(cuts, wav): onset-detect drum track, snap error per cut
- probe(video): ffprobe specs 1080x1920 / fps / duration
OCR fake-text check: not implemented (no OCR engine locally) -> manual
review item, stated in SKILL.md boundary.
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from common import W, H, detect_onsets, snap_to_beats
from frame_city import FRAME


def saliency(img):
    a = np.asarray(img.convert("RGB")).astype(np.float64)
    lum = a.mean(axis=2)
    sat = a.max(axis=2) - a.min(axis=2)
    sal = np.abs(lum - lum.mean()) + 0.7 * sat
    return sal / (sal.sum() + 1e-9)


def subject_centroid(img):
    sal = saliency(img)
    ys, xs = np.mgrid[0:img.height, 0:img.width]
    cx = float((sal * xs).sum() / img.width)
    cy = float((sal * ys).sum() / img.height)
    offset = max(abs(cx - 0.5), abs(cy - 0.5))
    return {"centroid": [round(cx, 3), round(cy, 3)],
            "offset": round(offset, 3), "pass": offset <= 0.12}


def edge_margin(img, band=0.08):
    sal = saliency(img)
    h, w = sal.shape
    bh, bw = int(h * band), int(w * band)
    edge = sal[:bh].sum() + sal[-bh:].sum() + sal[:, :bw].sum() + sal[:, -bw:].sum()
    # uniform-image expectation for 8% band = 1-0.84^2 = 0.294;
    # calibrated 2026-12-14: centered-subject test scenes measure ~0.32,
    # threshold 0.40 flags genuinely edge-heavy compositions.
    return {"edge_mass": round(float(edge), 3), "pass": float(edge) <= 0.40}


def dark_brightness(img):
    lum = float(np.asarray(img.convert("L")).mean())
    return {"mean_lum": round(lum, 1), "pass": lum <= 90}


def light_contrast(before, after, cx, cy, r=300):
    def zone(im):
        a = np.asarray(im.convert("L")).astype(np.float64)
        yy, xx = np.mgrid[0:H, 0:W]
        m = (xx - cx) ** 2 + (yy - cy) ** 2 <= r ** 2
        return float(a[m].mean())
    gain = zone(after) - zone(before)
    return {"lum_gain": round(gain, 1), "pass": gain >= 18}


def grab_frame(video, t, out):
    subprocess.run(["ffmpeg", "-y", "-ss", str(t), "-i", video,
                    "-frames:v", "1", out],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    return Image.open(out).convert("RGB")


def frame_lock(video, t, tmp="/tmp/_framelock.png"):
    """Find frame outer border: scan middle row for the dark frame color
    band; compare detected inner edges with locked FRAME rect."""
    img = grab_frame(video, t, tmp)
    a = np.asarray(img).astype(int)
    # scan a row through the top border bar (10px above inner top edge):
    # paper bg is light, border bar is one contiguous dark run whose
    # center must equal locked frame center.
    row = a[FRAME[1] - 10]
    lum = row.mean(axis=1)
    dark = np.nonzero(lum < 130)[0]
    if len(dark) == 0:
        return {"pass": False, "reason": "border not detected"}
    det_center = (int(dark.min()) + int(dark.max())) / 2
    lock_center = FRAME[0] + FRAME[2] / 2
    det_width = int(dark.max()) - int(dark.min()) + 1
    err = abs(det_center - lock_center)
    width_ok = FRAME[2] + 24 <= det_width <= FRAME[2] + 84
    return {"detected_center_x": det_center, "locked_center_x": lock_center,
            "center_err_px": round(err, 1), "detected_outer_width": det_width,
            "pass": err <= 3 and width_ok}


def beat_snap(cuts, wav_path):
    onsets = detect_onsets(wav_path)
    snapped, errs, oks = snap_to_beats(cuts, onsets)
    return {"onsets_found": len(onsets), "cut_err_ms": errs,
            "pass": all(oks)}


def probe(video):
    out = subprocess.check_output(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_streams", "-show_format", video])
    d = json.loads(out)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    fps = eval(v["avg_frame_rate"])
    return {"width": v["width"], "height": v["height"], "fps": round(fps, 2),
            "duration": round(float(d["format"]["duration"]), 2),
            "pass": v["width"] == W and v["height"] == H and abs(fps - 30) < 0.6}


def grandeur_storyboard(shots):
    """大气壮观 storyboard gate: wide/aerial shots >=50% of shots,
    full-screen grandeur shots (act 3 / finale / shot_type=fullscreen)
    >=2. shots items need 'shot_type' in {wide, medium, close, fullscreen}."""
    n = len(shots)
    wide = sum(1 for s in shots if s.get("shot_type") in ("wide", "fullscreen"))
    full = sum(1 for s in shots if s.get("shot_type") == "fullscreen")
    return {"wide_ratio": round(wide / n, 2), "fullscreen_shots": full,
            "pass": wide / n >= 0.5 and full >= 2}


def grandeur_still(img):
    """Scale proxy for a wide still: saliency-weighted spread.
    Grand scenes (sky/river/mountain layers) spread saliency across
    most of the frame; petty close-ups concentrate it. Effective-area
    fraction >=0.35 passes. Proxy only — human review still required."""
    sal = saliency(img)
    eff = float((sal > sal.mean()).mean())
    return {"saliency_spread": round(eff, 3), "pass": eff >= 0.35}

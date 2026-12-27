"""End-to-end sample test for both templates with program-generated scenes.

框中城 sample: 12 shots (4 acts) + title = ~11.4s (full template 24 shots/20s)
一笔点亮 sample: 12 shots + finale = ~14s (full template 26 shots/24s)
Structure complete, shot count reduced for test speed.
Outputs videos + contact sheets + JSON check report.
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from common import W, H, font, SANS, test_scene, synth_drum_track
import frame_city, light_city, selfcheck

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples-out")
WORK = os.path.join(OUT, "work")
os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True)


def contact_sheet(video, times, out, cols=4):
    thumbs = []
    for t in times:
        p = os.path.join(WORK, f"_cs_{abs(hash((video, t))) % 99999}.png")
        im = selfcheck.grab_frame(video, t, p).resize((270, 480))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 92, 34], fill=(0, 0, 0))
        d.text((8, 5), f"{t:.1f}s", font=font(SANS, 22), fill=(255, 255, 0))
        thumbs.append(im)
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 270, rows * 480), (30, 30, 30))
    for i, th in enumerate(thumbs):
        sheet.paste(th, ((i % cols) * 270, (i // cols) * 480))
    sheet.save(out)
    return out


def build_frame_city():
    acts = [0, 0, 0, 1, 1, 1, 2, 2, 2, 2, 3]  # 11 shots + title
    shots, checks = [], []
    for i, act in enumerate(acts):
        img = test_scene(100 + i, dark=False, label=f"TEST {i+1}")
        p = os.path.join(WORK, f"frame_{i:02d}.jpg"); img.save(p, quality=90)
        # durations on 112 BPM beat grid (period 0.5357s): alternate
        # 1-beat / 2-beat shots so every cut lands on a beat (avg 0.8s);
        # zoom-through = 3 beats.
        beats_n = 3 if act == 3 else (1 if i % 2 == 0 else 2)
        shots.append({"image": p, "act": act,
                      "shot_type": "fullscreen" if act == 3 else
                                   ("wide" if act in (0, 2) or i % 3 else "medium"),
                      "dur": round(beats_n * 60 / 112, 4)})
        checks.append({"shot": i + 1, "centroid": selfcheck.subject_centroid(img),
                       "edge": selfcheck.edge_margin(img),
                       "grandeur": selfcheck.grandeur_still(img)})
    cfg = {"city": "诸城", "slogan": "龙城潍水，千年诸城",
           "shots": shots, "title_dur": 2.6}
    cfg_p = os.path.join(WORK, "frame_cfg.json")
    json.dump(cfg, open(cfg_p, "w"), ensure_ascii=False)
    total = sum(s["dur"] for s in shots) + cfg["title_dur"]
    wav = os.path.join(WORK, "frame_drums.wav")
    beats = synth_drum_track(wav, total, bpm=112)
    video = os.path.join(OUT, "框中城-诸城样片-测试图版.mp4")
    frame_city.main(cfg_p, video, wav)
    cuts, acc = [], 0.0
    for s in shots[:-1]:
        acc += s["dur"]; cuts.append(round(acc, 3))
    report = {"video": video, "probe": selfcheck.probe(video),
              "expected_dur": round(total, 2),
              "frame_lock_act0": selfcheck.frame_lock(video, 0.4),
              "frame_lock_act2": selfcheck.frame_lock(video, 5.6),
              "beat_snap": selfcheck.beat_snap(cuts, wav),
              "grandeur": selfcheck.grandeur_storyboard(shots + [{"shot_type": "fullscreen"}]),
              "still_checks": checks}
    sheet = contact_sheet(video, [0.4, 1.2, 2.8, 3.6, 5.2, 6.0, 7.6, 8.6, 9.4, 10.6],
                          os.path.join(OUT, "框中城-样片接触表.jpg"))
    report["contact_sheet"] = sheet
    return report


def build_light_city():
    # entry/exit chain: exit of shot i == entry of shot i+1 (continuity)
    nodes = [(0.06, 0.22), (0.94, 0.30), (0.08, 0.38), (0.92, 0.26),
             (0.10, 0.30), (0.90, 0.40), (0.07, 0.28), (0.93, 0.34),
             (0.09, 0.24), (0.91, 0.32), (0.08, 0.36), (0.92, 0.28),
             (0.50, 0.20)]
    shots, checks = [], []
    for i in range(12):
        img = test_scene(200 + i, dark=True, label=f"TEST {i+1}")
        p = os.path.join(WORK, f"light_{i:02d}.jpg"); img.save(p, quality=90)
        shots.append({"image": p, "dur": 0.9,
                      "shot_type": "wide" if i % 3 != 2 else "medium",
                      "entry": list(nodes[i]), "landmark": [0.5, 0.55],
                      "exit": list(nodes[i + 1])})
        checks.append({"shot": i + 1, "dark": selfcheck.dark_brightness(img),
                       "grandeur": selfcheck.grandeur_still(img)})
    cfg = {"city": "临沂", "slogan": "一笔一画，点亮临沂",
           "shots": shots, "finale_dur": 3.6}
    cfg_p = os.path.join(WORK, "light_cfg.json")
    json.dump(cfg, open(cfg_p, "w"), ensure_ascii=False)
    total = sum(s["dur"] for s in shots) + cfg["finale_dur"]
    wav = os.path.join(WORK, "light_drums.wav")
    synth_drum_track(wav, total, bpm=100)
    video = os.path.join(OUT, "一笔点亮-临沂样片-测试图版.mp4")
    light_city.main(cfg_p, video, wav)
    # lighting contrast: frame before vs after first lighting moment
    before = selfcheck.grab_frame(video, 0.30, os.path.join(WORK, "_b.png"))
    after = selfcheck.grab_frame(video, 0.72, os.path.join(WORK, "_a.png"))
    cuts = [round(0.9 * (i + 1), 3) for i in range(11)]
    report = {"video": video, "probe": selfcheck.probe(video),
              "expected_dur": round(total, 2),
              "continuity_err_px": light_city.check_continuity(cfg),
              "light_contrast": selfcheck.light_contrast(before, after, W // 2, int(H * 0.55)),
              "beat_snap": selfcheck.beat_snap(cuts, wav),
              "grandeur": selfcheck.grandeur_storyboard(shots + [{"shot_type": "fullscreen"}] * 2),
              "still_checks": checks}
    sheet = contact_sheet(video, [0.3, 0.72, 1.4, 2.5, 4.0, 6.0, 8.0, 10.2, 11.6, 12.8, 13.8, 14.3],
                          os.path.join(OUT, "一笔点亮-样片接触表.jpg"))
    report["contact_sheet"] = sheet
    return report


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    report = {}
    if which in ("both", "frame"):
        report["frame_city"] = build_frame_city()
    if which in ("both", "light"):
        report["light_city"] = build_light_city()
    out = os.path.join(WORK, "check_report.json")
    json.dump(report, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=1))

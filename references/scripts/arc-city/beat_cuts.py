#!/usr/bin/env python3
"""鼓点切点与镜头时长编排（自研）。

两种模式：
  grid  按加速拍子网格生成切点（无现成配乐时先定节奏，配乐后配）：
        python3 beat_cuts.py grid --shots 36 --bpm0 116 --bpm1 137 --fps 24
  onset 从 wav 里检起音，把每个剪点吸附到最近的强起音：
        python3 beat_cuts.py onset music.wav --shots 36 --fps 24

输出 JSON：每镜 {shot, start_frame, frames, seconds}。
规则（拆解自参考片量测）：静帧 ≤0.6s（≤14 帧@24fps），长镜必须有运动；
快切段 0.25–0.5s/镜；片名镜 3–4s 静置收尾；剪点落在起音同一帧。
"""
import argparse, json, wave
import numpy as np


def grid_cuts(shots, bpm0, bpm1, fps, title_frames=96, intro_beats=2.0, target_seconds=24.0):
    """拍子从 bpm0 线性加速到 bpm1；每镜占 1 拍，快切段后段每镜半拍。"""
    times, t = [], 0.0
    for i in range(shots):
        frac = i / max(shots - 1, 1)
        bpm = bpm0 + (bpm1 - bpm0) * frac
        beats = intro_beats if i == 0 else (1.0 if frac < 0.55 else 0.5)
        if i == shots - 1:
            beats = title_frames / fps * bpm / 60.0
        times.append((t, beats * 60.0 / bpm))
        t += beats * 60.0 / bpm
    # 缩放到目标总时长（片名镜帧数固定，其余等比）
    body = sum(d for _, d in times[:-1])
    want = target_seconds - title_frames / fps
    k = want / body if body > 0 else 1.0
    times = [(st, d * k) for st, d in times[:-1]] + [times[-1]]
    out, frame = [], 0
    for i, (start, dur) in enumerate(times):
        frames = title_frames if i == len(times) - 1 else max(6, round(dur * fps))
        out.append(dict(shot=i + 1, start_frame=frame, frames=frames,
                        seconds=round(frames / fps, 3)))
        frame += frames
    return out


def onset_cuts(path, shots, fps, min_frames=6):
    with wave.open(path) as w:
        n, sr, ch, sw = w.getnframes(), w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype={1: np.int8, 2: np.int16, 4: np.int32}[sw]).astype(np.float64)
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    x /= (np.abs(x).max() + 1e-9)
    hop = int(sr * 0.01)
    energy = np.array([np.sqrt((x[i:i + hop] ** 2).mean() + 1e-12)
                       for i in range(0, len(x) - hop, hop)])
    flux = np.maximum(np.diff(np.log(energy + 1e-6)), 0)
    # 峰值拾取：局部最大且高于滑动中位 2.2 倍
    peaks = []
    for i in range(2, len(flux) - 2):
        lo, hi = max(0, i - 50), min(len(flux), i + 50)
        if flux[i] == flux[lo:hi].max() and flux[i] > 2.2 * np.median(flux[lo:hi]) and flux[i] > 0.15:
            if not peaks or i - peaks[-1] > 12:      # ≥120ms 间隔
                peaks.append(i)
    onset_times = [p * 0.01 for p in peaks]
    total = len(x) / sr
    # 在起音里挑 shots-1 个剪点：按时间均匀分段，每段取最强起音
    cuts = [0.0]
    for s in range(1, shots):
        target = total * s / shots
        cand = [t for t in onset_times if cuts[-1] + min_frames / fps < t < total - 0.2]
        if not cand:
            break
        cuts.append(min(cand, key=lambda t: abs(t - target)))
    cuts.append(total)
    out = []
    for i in range(len(cuts) - 1):
        f0, f1 = round(cuts[i] * fps), round(cuts[i + 1] * fps)
        out.append(dict(shot=i + 1, start_frame=f0, frames=max(min_frames, f1 - f0),
                        seconds=round((f1 - f0) / fps, 3)))
    return out


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("grid")
    p.add_argument("--shots", type=int, default=36); p.add_argument("--bpm0", type=float, default=116)
    p.add_argument("--bpm1", type=float, default=137); p.add_argument("--fps", type=int, default=24)
    p.add_argument("--title-frames", type=int, default=96)
    p.add_argument("--target-seconds", type=float, default=24.0)
    p = sub.add_parser("onset")
    p.add_argument("wav"); p.add_argument("--shots", type=int, default=36)
    p.add_argument("--fps", type=int, default=24)
    a = ap.parse_args()
    rows = (grid_cuts(a.shots, a.bpm0, a.bpm1, a.fps, a.title_frames, target_seconds=a.target_seconds)
            if a.cmd == "grid" else onset_cuts(a.wav, a.shots, a.fps))
    print(json.dumps(dict(total_frames=sum(r["frames"] for r in rows),
                          total_seconds=round(sum(r["frames"] for r in rows) / a.fps, 2),
                          shots=rows), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

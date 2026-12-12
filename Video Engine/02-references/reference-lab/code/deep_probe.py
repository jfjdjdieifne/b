#!/usr/bin/env python3
"""deep_probe.py — measures HOW a video keeps the eye busy (reference OR our own render).

usage:  python3 deep_probe.py video.mp4 [--fps 10] [--t0 0 --t1 9999]
writes: <video>.probe.csv  (per-second)  and  <video>.probe.json (summary) ; prints summary

Per frame (320x180, streamed from ffmpeg, low RAM):
  * camera model: 3x3 grid block phase-correlation -> least-squares fit of
      translation (tx,ty) + uniform scale (zoom) + rotation   => "virtual camera" move
  * local motion: blocks whose vector disagrees with the camera fit => independent movers
  * cut: hue/luma histogram jump
  * renewal event: cut OR a block's local histogram changes a lot (new element enters / text appears)
NOTE: movers = connected regions of camera-compensated change; a large flat-colour object moving fast can count as 2 (leading+trailing edge). Pan speed reads ~20% low (window bias) - use for RELATIVE comparison (reference vs ours).
Summary = the numbers that separate "alive" montage from PowerPoint:
  cam_moving_pct, zoom_pct, mean_independent_movers, renewal interval, shot lengths, still windows.
"""
import sys, subprocess, json, math, os, argparse
import numpy as np
from scipy import ndimage as ndi

ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--fps", type=float, default=10)
ap.add_argument("--t0", type=float, default=0); ap.add_argument("--t1", type=float, default=1e9)
A = ap.parse_args()
FF = subprocess.check_output(["python3", "-c", "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"], text=True).strip()
W, H = 320, 180
cmd = [FF, "-v", "error", "-ss", str(A.t0)] + (["-t", str(A.t1 - A.t0)] if A.t1 < 1e8 else []) + \
      ["-i", A.video, "-an", "-vf", f"fps={A.fps},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)

GX, GY = 4, 3                           # block grid
bw, bh = W // GX, H // GY
win = np.outer(np.hanning(bh), np.hanning(bw)).astype(np.float32)
cent = [((i + 0.5) * bw - W / 2, (j + 0.5) * bh - H / 2) for j in range(GY) for i in range(GX)]

def pc(a, b):
    """phase correlation shift of b relative to a (sub-pixel), plus peak strength"""
    Fa = np.fft.rfft2(a * win); Fb = np.fft.rfft2(b * win)
    R = Fa.conj() * Fb; R /= np.abs(R) + 1e-6
    r = np.fft.irfft2(R, s=a.shape)
    k = np.argmax(r); y, x = divmod(k, r.shape[1]); pk = r[y, x]
    def sub(c, n, arr):  # parabolic refine
        cm, cp = arr[(c - 1) % n], arr[(c + 1) % n]; c0 = arr[c]
        d = (cm - cp) / (2 * (cm - 2 * c0 + cp) + 1e-9); return c + float(np.clip(d, -0.5, 0.5))
    xs = sub(x, r.shape[1], r[y, :]); ys = sub(y, r.shape[0], r[:, x])
    if xs > r.shape[1] / 2: xs -= r.shape[1]
    if ys > r.shape[0] / 2: ys -= r.shape[0]
    return xs, ys, float(pk)

def hist(rgb):
    mx = rgb.max(2); mn = rgb.min(2); c = mx - mn
    hsv_h = np.zeros_like(mx)
    m = c > 12
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hh = np.where(mx == r, (g - b) / (c + 1e-6) % 6, np.where(mx == g, (b - r) / (c + 1e-6) + 2, (r - g) / (c + 1e-6) + 4))
    hsv_h = (hh / 6 * 12).astype(int) % 12
    h1 = np.bincount(hsv_h[m].ravel(), minlength=12).astype(np.float32)
    h2 = np.bincount((mx.ravel() / 32).astype(int).clip(0, 7), minlength=8).astype(np.float32)
    h = np.concatenate([h1, h2]); return h / (h.sum() + 1e-6)

rows = []; prev = None; prevh = None; prevbh = None; fi = 0
while True:
    buf = p.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    rgb = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
    g = rgb.mean(2)
    t = A.t0 + fi / A.fps; fi += 1
    h = hist(rgb)
    bhs = [hist(rgb[j * bh:(j + 1) * bh, i * bw:(i + 1) * bw]) for j in range(GY) for i in range(GX)]
    cut = 0.0; tx = ty = zoom = rot = 0.0; movers = 0; resid = 0.0; renew = 0; texture = float(g.std())
    if prev is not None:
        cut = float(np.abs(h - prevh).sum())
        vec = []; ok = []
        for j in range(GY):
            for i in range(GX):
                a = prev[j * bh:(j + 1) * bh, i * bw:(i + 1) * bw]; b = g[j * bh:(j + 1) * bh, i * bw:(i + 1) * bw]
                if a.std() < 3 and b.std() < 3: vec.append((0, 0)); ok.append(False); continue
                x, y, pk = pc(a, b); vec.append((x, y)); ok.append(pk > 0.08)
        vec = np.array(vec); ok = np.array(ok)
        if cut < 0.5 and ok.sum() >= 4:
            # fit v = t + s*c + rot*perp(c)
            Ms = []; bs = []
            for (cx, cy), (vx, vy), o in zip(cent, vec, ok):
                if not o: continue
                Ms.append([1, 0, cx, -cy]); bs.append(vx)
                Ms.append([0, 1, cy, cx]); bs.append(vy)
            use = ok.copy()
            for it in range(3):                      # robust: drop blocks that disagree (they hold moving objects)
                Ms = []; bs = []
                for (cx, cy), (vx, vy), o in zip(cent, vec, use):
                    if not o: continue
                    Ms.append([1, 0, cx, -cy]); bs.append(vx); Ms.append([0, 1, cy, cx]); bs.append(vy)
                sol, *_ = np.linalg.lstsq(np.array(Ms), np.array(bs), rcond=None)
                tx, ty, zoom, rot = [float(v) for v in sol]
                pred = np.array([[tx + zoom * cx - rot * cy, ty + zoom * cy + rot * cx] for cx, cy in cent])
                err = np.linalg.norm(vec - pred, axis=1)
                lim = max(0.6, 2.5 * float(np.median(err[use])))
                nu = ok & (err <= lim)
                if nu.sum() < 4 or (nu == use).all(): break
                use = nu
            zoom = zoom / max(1, 1)  # per-pixel-from-center scale rate
        if cut < 0.5:
            # warp previous frame by the camera model, residual = things moving on their own
            c, s_ = 1 + zoom, rot
            # output (y,x) centred -> source = inv(A)(p - t)
            Am = np.array([[c, s_], [-s_, c]]); Ai = np.linalg.inv(Am)   # rows: (y, x) with rot sign for image coords
            off = np.array([H / 2, W / 2]) - Ai @ (np.array([H / 2, W / 2]) + np.array([ty, tx]))
            wp = ndi.affine_transform(prev, Ai, offset=off, order=1, mode="nearest")
            d = ndi.uniform_filter(np.abs(g - wp), 3)[6:-6, 6:-6]
            m = ndi.binary_opening(d > 16, iterations=1)
            lab, n = ndi.label(ndi.binary_dilation(m, iterations=10))   # merge leading/trailing edges of one object
            if n:
                areas = ndi.sum(m, lab, range(1, n + 1)); movers = int((areas > 40).sum()); resid = float(m.mean())
        bd = np.array([np.abs(a - b).sum() for a, b in zip(bhs, prevbh)])
        renew = int(cut > 0.5 or (bd > 0.6).sum() >= 1)
    rows.append((t, cut, tx, ty, zoom, rot, movers, resid, renew, texture))
    prev = g; prevh = h; prevbh = bhs
p.wait()
R = np.array(rows)
if len(R) < 5: print("too short"); sys.exit(1)
fps = A.fps
t, cut, tx, ty, zoom, rot, movers, resid, renew, tex = R.T
iscut = cut > 0.5
pan = np.hypot(tx, ty) * (1920 / W) * fps         # px/s at 1080p scale
zr = np.abs(zoom) * fps                           # relative scale change / s
rr = np.degrees(np.abs(rot)) * fps
cam_move = ((pan > 12) | (zr > 0.01) | (rr > 0.3)) & ~iscut
alive = cam_move | (movers >= 1) | (renew > 0)
# still windows
longest = cur = 0
for a in alive:
    cur = 0 if a else cur + 1; longest = max(longest, cur)
cuts_t = t[iscut]
shots = np.diff(np.concatenate([[t[0]], cuts_t, [t[-1]]]))
ev_t = t[renew > 0]
gaps = np.diff(ev_t) if len(ev_t) > 1 else np.array([t[-1] - t[0]])
summ = {
    "video": os.path.basename(A.video), "seconds": round(float(t[-1] - t[0]), 1), "fps_probe": fps,
    "cuts": int(iscut.sum()), "avg_shot_s": round(float(shots.mean()), 2), "median_shot_s": round(float(np.median(shots)), 2),
    "cam_moving_pct": round(100 * float(cam_move.mean()), 1),
    "pan_pct": round(100 * float(((pan > 12) & ~iscut).mean()), 1),
    "zoom_pct": round(100 * float(((zr > 0.01) & ~iscut).mean()), 1),
    "rot_pct": round(100 * float(((rr > 0.3) & ~iscut).mean()), 1),
    "mean_pan_px_s": round(float(np.median(pan[cam_move])) if cam_move.any() else 0, 1),
    "mean_independent_movers": round(float(movers[~iscut].mean()), 2),
    "frames_with_2plus_movers_pct": round(100 * float((movers >= 2).mean()), 1),
    "renewals_per_10s": round(float(renew.sum() / (t[-1] - t[0]) * 10), 1),
    "median_renewal_gap_s": round(float(np.median(gaps)), 2),
    "p90_renewal_gap_s": round(float(np.percentile(gaps, 90)), 2),
    "longest_still_s": round(longest / fps, 2),
    "alive_pct": round(100 * float(alive.mean()), 1),
}
base = A.video + (f".{int(A.t0)}-{int(min(A.t1, t[-1]))}" if (A.t0 > 0 or A.t1 < 1e8) else "")
with open(base + ".probe.csv", "w") as f:
    f.write("sec,cuts,cam_move_frac,pan_px_s,zoom_rate,movers_mean,renewals\n")
    for s in range(int(t[0]), int(t[-1]) + 1):
        m = (t >= s) & (t < s + 1)
        if not m.any(): continue
        f.write(f"{s},{int(iscut[m].sum())},{cam_move[m].mean():.2f},{pan[m].mean():.0f},{zr[m].mean():.3f},{movers[m].mean():.2f},{int(renew[m].sum())}\n")
json.dump(summ, open(base + ".probe.json", "w"), indent=1)
for k, v in summ.items(): print(f"{k:30s} {v}")

#!/usr/bin/env python3
"""micro_events.py — full-frame-rate coverage so NOTHING between the 2fps samples is missed.

Why: a 2fps filmstrip samples every 0.5s; flash shots <0.5s, pop-ins, decodes, whips, overshoots and
sub-second motions can fall between samples. This tool reads EVERY frame (native fps) and:
  1) finds every cut (hist L1) and every shot shorter than 0.5s (invisible at 2fps)
  2) finds every intra-shot motion event (local block-change bursts, global whips, flashes)
  3) writes native-fps micro sheets: each row = one event, 12 consecutive frames (t-3 .. t+8)
Usage:  python3 micro_events.py VIDEO OUTDIR [--rows 6]
Output: OUTDIR/events.json, OUTDIR/micro/mNNN_<t0>-<t1>.jpg (pages in time order), OUTDIR/frames.u8 (memmap cache)
Memory-safe: frames streamed at 192x108 into a disk memmap (not RAM).
"""
import sys, os, json, subprocess, argparse, numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 192, 108
try: FNT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)
except Exception: FNT = ImageFont.load_default()

def fps_of(v):
    out = subprocess.run([FF, "-i", v], capture_output=True, text=True).stderr
    import re
    m = re.search(r"(\d+(?:\.\d+)?) fps", out); return float(m.group(1)) if m else 30.0

def tc(t): return f"{int(t//60)}:{t%60:05.2f}"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("--rows", type=int, default=6)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); os.makedirs(os.path.join(a.out, "micro"), exist_ok=True)
    fps = fps_of(a.video); fs = W * H * 3
    os.makedirs("/home/user/build/cache", exist_ok=True)  # big cache OUTSIDE the snapshot
    cache = os.path.join("/home/user/build/cache", os.path.basename(os.path.normpath(os.path.dirname(os.path.abspath(a.out)))) + "_frames.u8")
    if not os.path.exists(cache + ".done"):
        p = subprocess.Popen([FF, "-v", "error", "-i", a.video, "-an", "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=fs * 8)
        with open(cache, "wb") as f:
            while True:
                b = p.stdout.read(fs)
                if len(b) < fs: break
                f.write(b)
        p.wait(); open(cache + ".done", "w").write("1")
    n = os.path.getsize(cache) // fs
    M = np.memmap(cache, np.uint8, "r", shape=(n, H, W, 3))
    # ---- per-frame features ----
    BX, BY = 16, 9; bw, bh = W // BX, H // BY
    hist_l1 = np.zeros(n); dglob = np.zeros(n); nact = np.zeros(n); energy = np.zeros(n)
    prev = None; prevh = None; hist_g = []
    lag = 2 if fps > 45 else 1   # at 60fps compare with 2 frames back so slow-ish motions still register
    for i in range(n):
        g = M[i].astype(np.float32).mean(2)
        h = np.histogram(M[i][::2, ::2].reshape(-1, 3) // 32 @ np.array([64, 8, 1]), bins=512, range=(0, 512))[0].astype(np.float32)
        h /= h.sum() + 1e-6
        hist_g.append(g); hist_g = hist_g[-(lag + 1):]
        if prev is not None:
            d = np.abs(g - hist_g[0]); dglob[i] = d.mean()
            blk = d[:bh * BY, :bw * BX].reshape(BY, bh, BX, bw).mean((1, 3))
            act = blk > 10; nact[i] = act.sum(); energy[i] = blk[act].sum()
            hist_l1[i] = np.abs(h - prevh).sum()
        prev, prevh = g, h
    cuts = [i for i in range(1, n) if hist_l1[i] > 0.5]
    # merge cut frames within 2 frames (dissolves)
    cm = []
    for c in cuts:
        if not cm or c - cm[-1] > 2: cm.append(c)
    bounds = [0] + cm + [n]
    shots = [(bounds[k], bounds[k + 1]) for k in range(len(bounds) - 1)]
    short = [(s / fps, (e - s) / fps) for s, e in shots if (e - s) / fps < 0.5]
    # ---- intra-shot events: energy peaks relative to a rolling baseline ----
    cutset = set(cm); ev = []
    k = int(fps * 1.0)
    base = np.array([np.median(energy[max(0, i - k):i + 1]) for i in range(n)])
    for i in range(2, n - 1):
        if i in cutset or (i - 1) in cutset: continue
        e = energy[i]
        if e > 40 and e >= energy[i - 1] and e >= energy[i + 1] and e > 2.2 * base[i] + 15:
            kind = "whip/global" if nact[i] > 0.6 * BX * BY else ("flash" if dglob[i] > 40 else "local")
            ev.append({"f": i, "t": round(i / fps, 3), "kind": kind, "blocks": int(nact[i]), "energy": round(float(e), 1)})
    # merge events closer than 0.25s (keep strongest)
    merged = []
    for e in ev:
        if merged and e["f"] - merged[-1]["f"] < fps * 0.25:
            if e["energy"] > merged[-1]["energy"]: merged[-1] = e
        else: merged.append(e)
    for s, e_ in short: merged.append({"f": int(s * fps), "t": round(s, 3), "kind": f"short_shot {e_:.2f}s", "blocks": -1, "energy": -1})
    for c in cm: pass
    merged.sort(key=lambda x: x["f"])
    json.dump({"fps": fps, "frames": n, "cuts": [round(c / fps, 3) for c in cm], "short_shots_lt_0.5s": short, "events": merged},
              open(os.path.join(a.out, "events.json"), "w"), indent=0)
    # ---- micro sheets ----
    rows = a.rows; cols = 12; tw, th = 160, 90
    for p0 in range(0, len(merged), rows):
        grp = merged[p0:p0 + rows]
        S = Image.new("RGB", (cols * (tw + 2) + 110, len(grp) * (th + 4) + 4), (12, 12, 16)); d = ImageDraw.Draw(S)
        for r, e in enumerate(grp):
            y = 4 + r * (th + 4)
            d.text((4, y + 4), tc(e["t"]), font=FNT, fill=(255, 220, 90)); d.text((4, y + 22), e["kind"][:14], font=FNT, fill=(150, 220, 255))
            for c in range(cols):
                st = max(1, round(fps / 30)); fi = min(max(e["f"] + (c - 3) * st, 0), n - 1)  # 30fps-equivalent steps, 12 frames = 0.4s
                S.paste(Image.fromarray(np.ascontiguousarray(M[fi])).resize((tw, th)), (110 + c * (tw + 2), y))
                if fi in cutset: d.rectangle([110 + c * (tw + 2), y, 110 + c * (tw + 2) + tw - 1, y + th - 1], outline=(255, 60, 60), width=2)
        name = f"m{p0 // rows + 1:03d}_{tc(grp[0]['t']).replace(':', 'm')}-{tc(grp[-1]['t']).replace(':', 'm')}.jpg"
        S.save(os.path.join(a.out, "micro", name), quality=82)
    print(f"fps={fps} frames={n} cuts={len(cm)} short_shots<0.5s={len(short)} events={len(merged)} pages={-(-len(merged)//rows)}")

if __name__ == "__main__": main()

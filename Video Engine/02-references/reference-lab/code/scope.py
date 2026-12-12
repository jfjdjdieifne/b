#!/usr/bin/env python3
"""scope.py — microscope tools for studying HOW a shot is built.

  python3 scope.py burst VIDEO T0 DUR [FPS=15] OUT.jpg   native-rate frame strip (easing, blur, overshoot, overlap)
  python3 scope.py xray  VIDEO T0 T1 OUT.jpg            layer x-ray of one shot:
        [first | middle | last]  +  [static layer (temporal median) | motion heat | heat over median]
        -> which parts are background, which move, how many separate layers/parallax depths.
  python3 scope.py hires VIDEO T OUT.jpg                 one full-res frame (texture/typography detail)
"""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
FF = subprocess.check_output(["python3", "-c", "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"], text=True).strip()
try: FNT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
except Exception: FNT = ImageFont.load_default()

def grab(video, t0, dur, fps, w, h):
    cmd = [FF, "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", video, "-an",
           "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[:n * w * h * 3], np.uint8).reshape(n, h, w, 3)

def tc(t): return f"{int(t // 60)}:{t % 60:05.2f}"

def burst(video, t0, dur, fps, out, w=400):
    h = int(w * 9 / 16) // 2 * 2
    fr = grab(video, t0, dur, fps, w, h); cols = 6
    rows = (len(fr) + cols - 1) // cols
    S = Image.new("RGB", (cols * (w + 4) + 4, rows * (h + 22) + 4), (10, 10, 14)); d = ImageDraw.Draw(S)
    for i, f in enumerate(fr):
        x = 4 + (i % cols) * (w + 4); y = 4 + (i // cols) * (h + 22)
        S.paste(Image.fromarray(f), (x, y + 18)); d.text((x + 2, y), f"{tc(t0 + i / fps)}  #{i}", font=FNT, fill=(255, 220, 90))
    S.save(out, quality=85); print(out, len(fr), "frames")

def xray(video, t0, t1, out, w=640):
    h = 360
    fr = grab(video, t0, t1 - t0, 8, w, h).astype(np.float32)
    if len(fr) < 3: print("too short"); return
    med = np.median(fr, 0)
    heat = fr.std(0).mean(2); heat = np.clip(heat / max(np.percentile(heat, 99), 1), 0, 1)
    hc = np.zeros((h, w, 3), np.float32)
    hc[..., 0] = np.clip(heat * 2, 0, 1); hc[..., 1] = np.clip(heat * 2 - 0.6, 0, 1); hc[..., 2] = np.clip(0.4 - heat, 0, 1) * 0.6
    over = med * 0.45 + hc * 255 * 0.75
    panels = [fr[0], fr[len(fr) // 2], fr[-1], med, hc * 255, over]
    names = [f"first {tc(t0)}", "middle", f"last {tc(t1)}", "STATIC LAYER (median)", "MOTION HEAT", "heat over static"]
    S = Image.new("RGB", (3 * (w + 6) + 6, 2 * (h + 26) + 6), (10, 10, 14)); d = ImageDraw.Draw(S)
    for i, (p, n) in enumerate(zip(panels, names)):
        x = 6 + (i % 3) * (w + 6); y = 6 + (i // 3) * (h + 26)
        S.paste(Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)), (x, y + 22)); d.text((x + 2, y + 2), n, font=FNT, fill=(255, 220, 90))
    S.save(out, quality=85); print(out, len(fr), "frames")

def hires(video, t, out):
    subprocess.run([FF, "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-q:v", "3", out]); print(out)

if __name__ == "__main__":
    c = sys.argv[1]; a = sys.argv[2:]
    if c == "burst":
        fps = float(a[3]) if len(a) > 4 else 15; burst(a[0], float(a[1]), float(a[2]), fps, a[-1])
    elif c == "xray": xray(a[0], float(a[1]), float(a[2]), a[3])
    elif c == "hires": hires(a[0], float(a[1]), a[2])

"""GOLD timeline: assembles Scenes exactly like ww1_intro_v2.frame() — scene fn → RGB → boundary whips → boundary flashes →
finish(grain). Adds: parallel resumable render (2 workers), preview stills, contact sheet, mux with the mix.
A project file defines VIDEO = Video(scenes=[...], dur=..., whips={t: dir}, flashes={t: amount}, build='name') and calls cli(VIDEO).
"""
import os, sys, subprocess, time
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import fxkit as X
from PIL import Image
try:
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
except Exception: FF = "ffmpeg"

class Video:
    def __init__(self, scenes, dur, whips=None, flashes=None, build="video", fps=30, grain=5.5, audio=None):
        self.scenes, self.dur, self.whips, self.flashes = scenes, dur, whips or {}, flashes or {}
        self.fps, self.grain, self.audio = fps, grain, audio
        self.build = os.path.join("/home/user/build/gold", build); os.makedirs(self.build, exist_ok=True)
    def frame(self, t):
        for sc in self.scenes:
            if sc.t0 <= t < sc.t1: img = sc(t); break
        else: img = self.scenes[-1](self.dur - 0.01)
        img = img.convert("RGB")
        for c, dr in self.whips.items():
            dd = abs(t - c)
            if dd < 0.14: img = X.whip(img, (1 - dd/0.14)**1.5, dr)
        for c, a in self.flashes.items():
            if 0 <= t - c < 0.2: img = X.flash(img, a*(1 - (t - c)/0.2))
        return X.finish(img, t, grain=self.grain)

_V = {}
def _job(args):
    i, fp = args
    if os.path.exists(fp): return i
    _V["v"].frame(i/_V["v"].fps).save(fp + ".tmp.jpg", quality=93); os.replace(fp + ".tmp.jpg", fp)
    return i

def render(v, workers=2, t0=0.0, t1=None):
    dst = os.path.join(v.build, "frames"); os.makedirs(dst, exist_ok=True)
    n = int(round(v.dur*v.fps)); k0, k1 = int(t0*v.fps), min(n, int((t1 or v.dur)*v.fps))
    jobs = [(i, f"{dst}/f{i:05d}.jpg") for i in range(k0, k1)]
    _V["v"] = v; st = time.time(); done = 0
    with Pool(workers) as pool:          # fork: workers inherit the built scenes
        for _ in pool.imap_unordered(_job, jobs, chunksize=2):
            done += 1
            if done % 60 == 0: print(f"frame {done}/{len(jobs)}  {(time.time()-st)/done:.2f}s/f  eta {(time.time()-st)/done*(len(jobs)-done)/60:.1f} min", flush=True)
    print("FRAMES DONE", flush=True)

def encode(v, out=None, audio=None):
    out = out or os.path.join(v.build, os.path.basename(v.build) + ".mp4")
    cmd = [FF, "-y", "-v", "error", "-framerate", str(v.fps), "-i", os.path.join(v.build, "frames", "f%05d.jpg")]
    a = audio or v.audio
    if a and os.path.exists(a): cmd += ["-i", a, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "16M", "-bufsize", "32M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.check_call(cmd); print("wrote", out); return out

def preview(v, times):
    os.makedirs(os.path.join(v.build, "prev"), exist_ok=True); outs = []
    for s in times:
        p = os.path.join(v.build, "prev", f"prev_{float(s):05.2f}.jpg"); v.frame(float(s)).save(p, quality=88); outs.append(p); print(p)
    return outs

def sheet(v, times, out_name, cols=4, w=480):
    """contact sheet of stills (ALWAYS a new file name — the viewer caches by path)"""
    ims = [v.frame(float(s)).resize((w, w*9//16)) for s in times]
    rows = (len(ims) + cols - 1)//cols; S = Image.new("RGB", (cols*w, rows*w*9//16))
    for k, im in enumerate(ims): S.paste(im, ((k % cols)*w, (k//cols)*w*9//16))
    p = os.path.join(v.build, out_name); S.save(p, quality=85); print(p); return p

def cli(v):
    a = sys.argv[1:] or ["help"]
    if a[0] == "preview": preview(v, a[1:])
    elif a[0] == "sheet": sheet(v, a[2:], a[1])
    elif a[0] == "render": render(v, workers=int(os.environ.get("WORKERS", 2)))
    elif a[0] == "encode": encode(v)
    else: print("usage: video.py preview T... | sheet NAME.jpg T... | render | encode")

"""GOLD audio — the WWI v2 score + SFX + mix (engine/ww1_v2_audio.py) as a reusable Score object. Same synthesis, same levels:
  * drone bed (minor partials) whose swell follows the story (keys), air noise, optional 8th-note ostinato, heartbeat thumps
  * SFX: tick (counting/typing), boom (big hit), stamp (stamp/verdict), crack (gunshot/glass), clank (chain/metal),
         whoosh (whip/camera rush; lead 0.7·d before the cut), thump (object lands)
  * mix: VO + bed 17 dB under the VO with sidechain duck + SFX 12 dB under the VO (USER RULE: SFX never loud) → loudnorm −16 LUFS / TP −1.5
Proof: projects/ww1/audio.py reproduces the original mix (tools/regress_ww1_audio.py).
Event ORDER matters for exact reproduction (shared RNG) — call sfx in the order you want them generated.
"""
import numpy as np, subprocess
from scipy.signal import lfilter
try:
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
except Exception: FF = "ffmpeg"
SR = 44100

def lp(x, a): return lfilter([1 - a], [1, -a], x).astype(np.float32)
def hp(x, a): return (x - lp(x, a)).astype(np.float32)
def rms_db(x): return 20*np.log10(np.sqrt(np.mean(x[x != 0]**2)) + 1e-9)

class Score:
    def __init__(self, dur, seed=1):
        self.dur = dur; self.n = n = int(dur*SR); self.t = np.arange(n)/SR
        self.rng = np.random.default_rng(seed)
        self.mus = np.zeros(n, np.float32); self.sfx = np.zeros(n, np.float32)

    # ---------------------------------------------------------------- music
    def bed(self, swell_t, swell_v, partials=((36.71, .30), (73.42, .22), (110.0, .12), (146.83, .07), (174.61, .05)), air=0.25):
        """drone in D minor by default; swell keys = the story's tension curve (rise into each reveal, dip on pauses)"""
        t = self.t; sw = np.interp(t, swell_t, swell_v)
        for f, a in partials:
            self.mus += a*np.sin(2*np.pi*f*t + 0.3*np.sin(2*np.pi*0.11*t))*sw
        self.mus += lp(self.rng.normal(0, 1, self.n).astype(np.float32), 0.97)*air*sw
        return self

    def ostinato(self, t_start, t_end, env_t, env_v, bpm=96, notes=(73.42, 73.42, 87.31, 73.42, 65.41, 73.42, 87.31, 98.0), mute=(), gain=0.22):
        """low string-ish 8ths — the 'clock' of a sequence of events; mute windows = breaths/pauses"""
        t = self.t; n = self.n; step = 60/bpm/2
        saw = lambda f: 2*((t*f) % 1) - 1
        ost = np.zeros(n, np.float32); k = 0; tt = t_start
        while tt < t_end:
            if not any(a < tt < b for a, b in mute):
                f = notes[k % len(notes)]; i0 = int(tt*SR); L = int(step*SR*0.9)
                seg = (saw(f)[i0:i0 + L] + 0.5*saw(f*2.003)[i0:i0 + L]) * np.exp(-np.arange(L)/SR*6)
                ost[i0:i0 + L] += seg[:max(0, min(L, n - i0))]
            k += 1; tt += step
        self.mus += lp(ost, 0.86)*gain*np.interp(t, env_t, env_v)
        return self

    def _thump(self, at, g=1.0, f0=70, f1=38, d=0.35):
        i0 = int(at*SR); L = int(d*SR); k = np.arange(L)/SR
        f = f1 + (f0 - f1)*np.exp(-k*12); ph = 2*np.pi*np.cumsum(f)/SR
        seg = np.sin(ph)*np.exp(-k*9)*g; i1 = min(self.n, i0 + L); return i0, seg[:i1 - i0]
    def _add(self, buf, sfn):
        i0, seg = sfn; buf[i0:i0 + len(seg)] += seg

    def heartbeat(self, t_start, t_end, period=0.62, g=0.5):
        """double low thumps = tension of a countdown"""
        for b in np.arange(t_start, t_end, period):
            self._add(self.mus, self._thump(b, g)); self._add(self.mus, self._thump(b + .18, g*0.6))
        return self

    # ---------------------------------------------------------------- SFX (kept low by the mix)
    def boom(self, at, g=1.0):
        i0, s1 = self._thump(at, g, 90, 32, 1.2)
        L = len(s1); nz = lp(self.rng.normal(0, 1, L).astype(np.float32), 0.9)*np.exp(-np.arange(L)/SR*5)*0.5*g
        self._add(self.sfx, (i0, s1 + nz))
    def whoosh(self, at, d=0.45, g=0.5):
        i0 = int((at - d*0.7)*SR); L = int(d*SR); k = np.arange(L)/L
        nz = self.rng.normal(0, 1, L).astype(np.float32); nz = hp(lp(nz, 0.6 + 0.35*0), 0.995)
        self._add(self.sfx, (i0, nz*np.sin(np.pi*k)**2*g))
    def tick(self, at, g=0.25, f=2600):
        i0 = int(at*SR); L = int(0.03*SR); k = np.arange(L)/SR
        self._add(self.sfx, (i0, np.sin(2*np.pi*f*k)*np.exp(-k*180)*g))
    def crack(self, at, g=0.9):
        i0 = int(at*SR); L = int(0.5*SR); k = np.arange(L)/SR
        nz = self.rng.normal(0, 1, L).astype(np.float32)
        self._add(self.sfx, (i0, (nz*np.exp(-k*40) + 0.6*np.sin(2*np.pi*60*k)*np.exp(-k*8))*g))
    def clank(self, at, g=0.5):
        i0 = int(at*SR); L = int(0.9*SR); k = np.arange(L)/SR
        s = sum(np.sin(2*np.pi*f*k)*np.exp(-k*dd) for f, dd in [(523, 6), (1187, 9), (1795, 12), (2633, 16), (3410, 20)])
        self._add(self.sfx, (i0, s*g*0.4 + self.rng.normal(0, 1, L)*np.exp(-k*60)*g*0.5))
    def stamp(self, at, g=0.6):
        i0, a = self._thump(at, g, 120, 60, 0.25); L = len(a)
        self._add(self.sfx, (i0, a + lp(self.rng.normal(0, 1, L).astype(np.float32), 0.5)*np.exp(-np.arange(L)/SR*30)*g*0.6))
    def thump(self, at, g=0.35):
        self._add(self.sfx, self._thump(at, g))

    # ---------------------------------------------------------------- mix
    def mix(self, vo_path, out_wav, vo_offset=0.5, bed_under=17, sfx_under=12, lufs=-16, workdir="/home/user/build"):
        n = self.n; t = self.t
        raw = f"{workdir}/_vo.raw"
        subprocess.check_call([FF, "-y", "-loglevel", "error", "-i", vo_path, "-ac", "1", "-ar", str(SR), "-f", "f32le", raw])
        vo = np.fromfile(raw, np.float32)
        voice = np.zeros(n, np.float32); i0 = int(vo_offset*SR); voice[i0:i0 + len(vo)] = vo[:n - i0]
        e = lp(np.abs(voice), 0.9995); e = e/(e.max() + 1e-9)
        duck = 1 - 0.55*np.clip(e*2.2, 0, 1)
        vo_db = rms_db(voice); mus = self.mus.copy(); sfx = self.sfx.copy()
        mus *= 10**((vo_db - bed_under - rms_db(mus))/20); mus *= duck
        sfx *= 10**((vo_db - sfx_under - rms_db(sfx))/20); sfx *= (1 - 0.35*np.clip(e*2.2, 0, 1))
        fade = np.clip((self.dur - t)/0.7, 0, 1); fin = np.clip(t/0.3, 0, 1)
        mixd = (voice + mus + sfx)*fade*fin
        st = np.stack([mixd + 0.0*mus, mixd], 1).astype(np.float32)
        st.tofile(f"{workdir}/_mix.raw")
        subprocess.check_call([FF, "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", f"{workdir}/_mix.raw",
                               "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11", "-ar", str(SR), out_wav])
        out = subprocess.run([FF, "-hide_banner", "-i", out_wav, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        print("\n".join(l for l in out.strip().splitlines()[-12:] if "I:" in l or "Peak" in l))
        return out_wav

#!/usr/bin/env python3
"""sound_probe.py: how sound relates to the picture in a reference video (reusable for any video).
usage: python3 sound_probe.py VIDEO ANALYSIS_DIR [--t0 0 --t1 1e9]
Needs: ANALYSIS_DIR/metrics.json (cuts, black_frames), ANALYSIS_DIR/transcript.json (segments start/end/text)
Measures:
  1) cut_on_hit: % of cuts within ±80ms of an onset (an audio hit), compared with random times (baseline)
  2) whoosh/boom: the change in low (<150Hz) and high (>4kHz) band energy around a cut, against random
  3) cut_on_sentence: % of cuts within ±0.35s of the start/end of a narration sentence
  4) tempo: BPM estimated from onset autocorrelation for each 60s window + % of cuts on the beat grid
  5) black: the audio level inside black pauses compared with the 5s before them (does it go silent? does a boom start?)
  6) vo_gaps: narration gaps >0.6s, and what happens in them (music rises? a hit?)
Writes ANALYSIS_DIR/sound_probe.json + prints a summary.
"""
import sys, json, subprocess, argparse, os
import numpy as np
try:
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FF = "ffmpeg"
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("adir")
ap.add_argument("--t0", type=float, default=0); ap.add_argument("--t1", type=float, default=1e9)
A = ap.parse_args()
SR = 16000; HOP = 160  # 10ms
M = json.load(open(os.path.join(A.adir, "metrics.json")))
T = json.load(open(os.path.join(A.adir, "transcript.json")))
segs = T if isinstance(T, list) else T.get("segments", [])

# --- stream audio in chunks (memory: 2GB) ---
cmd = [FF, "-v", "error", "-ss", str(A.t0)] + (["-t", str(A.t1 - A.t0)] if A.t1 < 1e8 else []) + \
      ["-i", A.video, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]
p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
N = 1024; win = np.hanning(N).astype(np.float32)
freqs = np.fft.rfftfreq(N, 1 / SR)
lo = freqs < 150; hi = freqs > 4000; mid = (freqs >= 300) & (freqs <= 3400)
flux, rms, elo, ehi, emid = [], [], [], [], []
prev = None; buf = np.zeros(0, np.float32)
while True:
    raw = p.stdout.read(SR * 2 * 20)
    if not raw: break
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    buf = np.concatenate([buf, x])
    nfr = (len(buf) - N) // HOP
    if nfr <= 0: continue
    idx = np.arange(N)[None, :] + HOP * np.arange(nfr)[:, None]
    fr = buf[idx] * win
    S = np.abs(np.fft.rfft(fr, axis=1)).astype(np.float32)
    L = np.log1p(S * 10)
    if prev is None: prev = L[:1]
    d = np.diff(np.vstack([prev, L]), axis=0); prev = L[-1:]
    flux.append(np.maximum(d, 0).sum(1))
    rms.append(np.sqrt((fr ** 2).mean(1)))
    P = S ** 2
    elo.append(P[:, lo].sum(1)); ehi.append(P[:, hi].sum(1)); emid.append(P[:, mid].sum(1))
    buf = buf[HOP * nfr:]
p.wait()
flux = np.concatenate(flux); rms = np.concatenate(rms)
elo = np.concatenate(elo); ehi = np.concatenate(ehi); emid = np.concatenate(emid)
n = len(flux); dur = n / 100.0
db = 20 * np.log10(rms + 1e-6)
t_of = lambda i: A.t0 + i / 100.0
i_of = lambda t: int(round((t - A.t0) * 100))

# onsets: local peaks of flux above the median+k*mad in a 1s window
from scipy.ndimage import median_filter, maximum_filter
fl = flux / (np.percentile(flux, 99) + 1e-9)
med = median_filter(fl, 101); mad = median_filter(np.abs(fl - med), 101) + 1e-6
strong = (fl > med + 4 * mad) & (fl == maximum_filter(fl, 7)) & (fl > 0.15)
onsets = np.where(strong)[0]

# hits by band: a sharp energy rise (>6dB within 60ms) in the low band (boom/impact) and the high band (whoosh/riser/swish)
def band_hits(E, jump=6.0):
    e = 10 * np.log10(E + 1e-9); e = np.convolve(e, np.ones(3) / 3, "same")
    rise = e[6:] - e[:-6]; rise = np.concatenate([np.zeros(6), rise])
    pk = (rise > jump) & (rise == maximum_filter(rise, 31)) & (e > np.percentile(e, 40))
    return np.where(pk)[0]
low_hits = band_hits(elo); high_hits = band_hits(ehi)
def near(arr, ts, tol=0.1):
    if not len(arr) or not ts: return 0
    a = arr / 100.0 + A.t0
    return float(np.mean([np.min(np.abs(a - t)) <= tol for t in ts])) * 100

# speech pauses (micro gaps between phrases): a drop in dB >10 below the 2s moving median for ≥120ms
dbs = np.convolve(db, np.ones(5) / 5, "same"); locmed = median_filter(dbs, 201)
quiet = dbs < locmed - 10
pauses = []; k = 0
while k < n:
    if quiet[k]:
        j = k
        while j < n and quiet[j]: j += 1
        if j - k >= 12: pauses.append((k, j))
        k = j
    else: k += 1
def in_pause(ts, pad=0.12):
    if not pauses or not ts: return 0
    P = np.array(pauses) / 100.0 + A.t0
    return float(np.mean([np.any((P[:, 0] - pad <= t) & (t <= P[:, 1] + pad)) for t in ts])) * 100
# the music bed level: the median dB inside the pauses (what's under the narration) against the overall 90th percentile (the narration)
bed_db = float(np.median([np.median(db[a:b]) for a, b in pauses])) if pauses else None
vo_peak_db = float(np.percentile(db, 90))
arc = []
for w0 in range(0, n - 3000 + 1, 3000):
    pw = [np.median(db[a:b]) for a, b in pauses if w0 <= a < w0 + 3000]
    arc.append({"t": round(t_of(w0)), "bed_db": round(float(np.median(pw)), 1) if pw else None,
                "low_db": round(float(np.median(10 * np.log10(elo[w0:w0 + 3000] + 1e-9))), 1)})

def inrange(ts): return [t for t in ts if A.t0 + 0.5 < t < A.t0 + dur - 0.5]
cuts = inrange(M.get("cuts", []))
rng = np.random.default_rng(0)
rand = list(A.t0 + 0.5 + rng.random(max(400, len(cuts) * 3)) * (dur - 1))

def near_onset(ts, tol=0.08):
    if not len(onsets): return 0
    oi = onsets / 100.0 + A.t0
    return float(np.mean([np.min(np.abs(oi - t)) <= tol for t in ts])) * 100 if ts else 0
def band_jump(E, ts):
    out = []
    for t in ts:
        i = i_of(t); a = E[max(0, i - 50):max(1, i - 10)].mean(); b = E[i - 10:i + 30].max() if i > 10 else E[:i + 30].max()
        out.append(10 * np.log10((b + 1e-9) / (a + 1e-9)))
    return float(np.median(out)) if out else 0

starts = [s["start"] for s in segs]; ends = [s["end"] for s in segs]
bounds = np.array(sorted(starts + ends))
def near_sentence(ts, tol=0.35):
    b = bounds[(bounds > A.t0) & (bounds < A.t0 + dur)]
    return float(np.mean([np.min(np.abs(b - t)) <= tol for t in ts])) * 100 if ts and len(b) else 0

# tempo per 60s window
def bpm_window(i0, i1):
    e = fl[i0:i1] - fl[i0:i1].mean()
    if len(e) < 1000: return None
    ac = np.correlate(e, e, "full")[len(e) - 1:]
    lags = np.arange(len(ac)); lo_l, hi_l = int(100 * 60 / 180), int(100 * 60 / 70)
    k = lo_l + int(np.argmax(ac[lo_l:hi_l])); conf = ac[k] / (ac[0] + 1e-9)
    return 6000.0 / k, float(conf)
tempos = []
for w0 in range(0, n - 6000, 6000):
    r = bpm_window(w0, w0 + 6000)
    if r: tempos.append({"t": round(t_of(w0)), "bpm": round(r[0], 1), "conf": round(r[1], 2)})

# black pauses
blacks = [(a, b) for a, b in M.get("black_frames", []) if b - a >= 0.8 and A.t0 + 5 < a < A.t0 + dur - 1]
blk = []
for a, b in blacks:
    ia, ib = i_of(a), i_of(b)
    blk.append({"t": round(a, 1), "len": round(b - a, 1), "db_before": round(float(np.median(db[ia - 500:ia])), 1),
                "db_inside": round(float(np.median(db[ia:ib])), 1),
                "hit_at_end": bool(any(abs(o / 100 + A.t0 - b) < 0.25 for o in onsets))})

# narration gaps
gaps = []
for s0, s1 in zip(segs[:-1], segs[1:]):
    g0, g1 = s0["end"], s1["start"]
    if g1 - g0 >= 0.6 and A.t0 < g0 < A.t0 + dur - 1:
        i0, i1 = i_of(g0), i_of(g1)
        gaps.append({"t": round(g0, 1), "len": round(g1 - g0, 1), "db": round(float(np.median(db[i0:i1])), 1),
                     "cut_inside": any(g0 - 0.1 <= c <= g1 + 0.1 for c in cuts)})
vo_db = float(np.median([np.median(db[i_of(s["start"]):max(i_of(s["start"]) + 1, i_of(s["end"]))]) for s in segs
                          if A.t0 < s["start"] < A.t0 + dur - 1] or [0]))

R = {
    "range": [A.t0, round(A.t0 + dur, 1)], "cuts": len(cuts), "onsets_per_10s": round(len(onsets) / dur * 10, 2),
    "cut_on_hit_pct": round(near_onset(cuts), 1), "random_on_hit_pct": round(near_onset(rand), 1),
    "low_jump_db_at_cut": round(band_jump(elo, cuts), 2), "low_jump_db_random": round(band_jump(elo, rand), 2),
    "high_jump_db_at_cut": round(band_jump(ehi, cuts), 2), "high_jump_db_random": round(band_jump(ehi, rand), 2),
    "low_hits_per_10s": round(len(low_hits) / dur * 10, 2), "high_hits_per_10s": round(len(high_hits) / dur * 10, 2),
    "cut_on_low_hit_pct": round(near(low_hits, cuts), 1), "random_on_low_hit_pct": round(near(low_hits, rand), 1),
    "cut_on_high_hit_pct": round(near(high_hits, cuts), 1), "random_on_high_hit_pct": round(near(high_hits, rand), 1),
    "speech_pauses_per_10s": round(len(pauses) / dur * 10, 2),
    "cut_in_speech_pause_pct": round(in_pause(cuts), 1), "random_in_speech_pause_pct": round(in_pause(rand), 1),
    "bed_db_in_pauses": round(bed_db, 1) if bed_db is not None else None, "vo_p90_db": round(vo_peak_db, 1),
    "bed_minus_vo_db": round(bed_db - vo_peak_db, 1) if bed_db is not None else None,
    "bed_arc_30s": arc,
    "cut_on_sentence_pct": round(near_sentence(cuts), 1), "random_on_sentence_pct": round(near_sentence(rand), 1),
    "median_db_under_vo": round(vo_db, 1),
    "tempo_windows": tempos, "black_pauses": blk,
    "vo_gaps_n": len(gaps), "vo_gaps_with_cut_pct": round(100 * np.mean([g["cut_inside"] for g in gaps]), 1) if gaps else 0,
    "vo_gap_median_db": round(float(np.median([g["db"] for g in gaps])), 1) if gaps else None,
    "vo_gaps": gaps[:400],
}
if os.environ.get("SPECTRO"):
    from PIL import Image, ImageDraw
    # a 10-second strip per row: the log spectrogram (0-8kHz) recomputed from the band energies is too thin, so we draw 4 lanes:
    # dB envelope / low-band / mid-band (speech) / high-band, with cut lines (red), black pauses (grey) and hits
    W_PER_S = 120; rows = int(np.ceil(dur / 10)); H = 150
    img = Image.new("RGB", (10 * W_PER_S + 60, rows * (H + 18)), (12, 12, 16)); d = ImageDraw.Draw(img)
    lanes = [("dB", db, (230, 230, 230)), ("low", 10*np.log10(elo+1e-9), (255, 140, 40)),
             ("mid", 10*np.log10(emid+1e-9), (90, 200, 255)), ("high", 10*np.log10(ehi+1e-9), (200, 120, 255))]
    for r in range(rows):
        y0 = r * (H + 18) + 16; ta = A.t0 + r * 10
        d.text((2, y0 - 14), f"{int(ta//60)}:{ta%60:04.1f}", fill=(255, 220, 120))
        for a, b in blacks:
            if b > ta and a < ta + 10:
                x0 = 60 + max(0, a - ta) * W_PER_S; x1 = 60 + min(10, b - ta) * W_PER_S
                d.rectangle([x0, y0, x1, y0 + H], fill=(45, 45, 55))
        for li, (nm, sig, col) in enumerate(lanes):
            ly = y0 + li * (H // 4); lh = H // 4 - 3
            seg = sig[i_of(ta) - i_of(A.t0): i_of(ta) - i_of(A.t0) + 1000]
            if not len(seg): continue
            lo_v, hi_v = np.percentile(sig, 5), np.percentile(sig, 99.5)
            pts = [(60 + k * W_PER_S / 100, ly + lh - lh * float(np.clip((v - lo_v) / (hi_v - lo_v + 1e-9), 0, 1))) for k, v in enumerate(seg)]
            d.line(pts, fill=col, width=1); d.text((4, ly + 2), nm, fill=col)
        for c in cuts:
            if ta <= c < ta + 10:
                x = 60 + (c - ta) * W_PER_S; d.line([x, y0, x, y0 + H], fill=(255, 40, 40), width=2)
        for arr, col, yy in ((low_hits, (255, 140, 40), y0 + H - 4), (high_hits, (200, 120, 255), y0 + H)):
            for o in arr:
                t = o / 100 + A.t0
                if ta <= t < ta + 10:
                    x = 60 + (t - ta) * W_PER_S; d.ellipse([x - 3, yy - 3, x + 3, yy + 3], fill=col)
        for sg in segs:
            if ta <= sg["start"] < ta + 10:
                x = 60 + (sg["start"] - ta) * W_PER_S; d.line([x, y0, x, y0 + 10], fill=(120, 255, 120), width=2)
    img.save(os.environ["SPECTRO"], quality=85)

suf = "" if (A.t0 == 0 and A.t1 > 1e8) else f".{int(A.t0)}-{int(A.t0 + dur)}"
json.dump(R, open(os.path.join(A.adir, f"sound_probe{suf}.json"), "w"), indent=1)
for k, v in R.items():
    if not isinstance(v, list): print(f"{k:28s} {v}")
print("tempo (first 10):", tempos[:10])
print("black pauses (first 15):", blk[:15])

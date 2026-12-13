"""
analyze.py — the forensic pass.

Three resolutions, as specified:
  1. coarse  (8 fps)   : structure — where does the film change?
  2. shot    (native)  : exact cut frame, transition type, camera model
  3. motion  (native)  : acceleration, event order inside the shot

Output is a Shot Event Graph: every claim carries a timestamp and a confidence,
and nothing is written that the pixels do not support.
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

from . import features as F
from .probe import Media, decode_audio, iter_frames, probe

COARSE_FPS = 8.0


# --------------------------------------------------------------------- audio
def analyze_audio(samples: np.ndarray, sr: int = 16000) -> dict:
    if samples.size == 0:
        return {"present": False}
    hop, win = int(0.010 * sr), int(0.040 * sr)
    n = max(1, (len(samples) - win) // hop)
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    idx = np.clip(idx, 0, len(samples) - 1)
    frames = samples[idx] * np.hanning(win)
    spec = np.abs(np.fft.rfft(frames, axis=1)) + 1e-9
    freqs = np.fft.rfftfreq(win, 1 / sr)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-12)
    db = 20 * np.log10(rms / (rms.max() + 1e-12) + 1e-9)
    flux = np.maximum(0, np.diff(spec, axis=0)).sum(axis=1)
    flux = np.concatenate([[0], flux])
    flatness = np.exp(np.log(spec).mean(axis=1)) / spec.mean(axis=1)
    voice = spec[:, (freqs > 300) & (freqs < 3400)].sum(axis=1) / spec.sum(axis=1)

    # beat strength: autocorrelation of the onset envelope, 0.3–1.2 s lag
    fz = flux - flux.mean()
    ac = np.correlate(fz, fz, mode="full")[len(fz) - 1:]
    ac /= ac[0] + 1e-9
    lo, hi = int(0.30 / 0.010), int(1.20 / 0.010)
    beat = float(ac[lo:hi].max()) if len(ac) > hi else 0.0
    beat_lag = float((lo + int(np.argmax(ac[lo:hi]))) * 0.010) if len(ac) > hi else 0.0

    silent = db < -38
    onsets = []
    thr = flux.mean() + 2.0 * flux.std()
    for i in range(1, len(flux) - 1):
        if flux[i] > thr and flux[i] >= flux[i - 1] and flux[i] > flux[i + 1] and not silent[i]:
            if not onsets or (i * 0.01 - onsets[-1]) > 0.12:
                onsets.append(round(i * 0.01, 2))

    sil = []
    i = 0
    while i < len(silent):
        if silent[i]:
            j = i
            while j < len(silent) and silent[j]:
                j += 1
            if (j - i) * 0.01 >= 0.30:
                sil.append([round(i * 0.01, 2), round(j * 0.01, 2)])
            i = j
        else:
            i += 1

    bed = "silent" if silent.mean() > 0.6 else ("rhythmic" if beat > 0.35 else "tonal/atmospheric")
    return {
        "present": True,
        "duration": round(len(samples) / sr, 2),
        "rms_db": [round(float(x), 1) for x in db[::10]],
        "peak_db": round(float(db.max()), 1),
        "onsets": onsets[:400],
        "silences": sil,
        "beat_strength": round(beat, 3),
        "beat_lag_s": round(beat_lag, 2),
        "spectral_flatness": round(float(flatness.mean()), 4),
        "voice_band_ratio": round(float(voice.mean()), 3),
        "bed": bed,
        "confidence": 0.55 if bed != "silent" else 0.9,   # heuristic, say so
    }


def _db_at(audio: dict, t: float) -> float:
    if not audio.get("present"):
        return -90.0
    rms = audio["rms_db"]
    i = int(t * 100)                                  # samples every 10 frames = 100 ms
    return rms[min(max(0, i), len(rms) - 1)] if rms else -90.0


# ---------------------------------------------------------------- visual pass
def coarse_pass(media: Media, fps: float = COARSE_FPS):
    feats, motions = [], []
    prev = None
    for t, rgb in iter_frames(media, fps, F.W, F.H):
        f = F.frame_features(t, rgb)
        if prev is not None:
            mo = F.estimate_motion(prev["gray"], f["gray"])
            aff = F.fit_affine(F.block_field(prev["gray"], f["gray"]))
            mo.update({"t": round(t, 3), "tx": aff["tx"], "ty": aff["ty"],
                       "k": aff["k"], "blocks": aff["blocks"]})
            motions.append(mo)
        feats.append(f)
        prev = f
    return feats, motions


def _change_series(motions, feats):
    """One number per frame pair: how much the *content* changed."""
    out = []
    for i, m in enumerate(motions):
        hd = F.hist_distance(feats[i]["hist"], feats[i + 1]["hist"])
        res = min(1.0, m["residual"] / 0.12)
        out.append({"t": m["t"], "hd": hd, "res": m["residual"],
                    "change": round(0.55 * res + 0.45 * min(1.0, hd / 0.60), 4)})
    return out


def _cut_candidates(series, min_gap=0.40):
    """Hard cuts are spikes; dissolves are runs. Both are found, separately."""
    if not series:
        return [], []
    v = np.array([s["change"] for s in series])
    med, mad = float(np.median(v)), float(np.median(np.abs(v - np.median(v)))) + 1e-6
    thr = max(0.42, med + 7.0 * mad)
    cuts, dissolves = [], []

    for i, s in enumerate(series):
        if s["change"] < thr:
            continue
        lo = max(0, i - 2)
        hi = min(len(series), i + 3)
        if s["change"] < v[lo:hi].max():
            continue                                   # not the peak
        cuts.append({"t": s["t"], "score": s["change"], "hd": round(s["hd"], 3),
                     "residual": round(s["res"], 4)})

    # dissolve: a sustained band of moderate change ending in a settled frame
    soft = max(0.11, med + 2.5 * mad)
    i = 0
    while i < len(series):
        if series[i]["change"] > thr:            # a spike is a cut, not a dissolve
            i += 1
            continue
        if series[i]["change"] > soft:
            j = i
            total = 0.0
            while j < len(series) and series[j]["change"] > soft * 0.7:
                total += series[j]["change"]
                j += 1
            dur = (j - i) / COARSE_FPS
            peak = max(series[k]["change"] for k in range(i, j))
            if 0.45 <= dur <= 2.2 and total > 1.0 and peak < thr:
                dissolves.append({"t": series[i]["t"], "score": round(total, 3),
                                  "dur": round(dur, 2), "kind": "dissolve"})
            i = j
        else:
            i += 1

    # keep the strongest candidate inside each gap
    def dedupe(items):
        items = sorted(items, key=lambda c: c["t"])
        out = []
        for c in items:
            if out and c["t"] - out[-1]["t"] < min_gap:
                if c["score"] > out[-1]["score"]:
                    out[-1] = c
            else:
                out.append(c)
        return out

    merged = dedupe(cuts)
    for d in dissolves:
        near = [c for c in merged if abs(d["t"] - c["t"]) < min_gap]
        if near:
            near[0]["dissolve"] = d["dur"]          # a run beats a spike: keep both facts
        else:
            merged.append({"t": d["t"], "score": d["score"], "hd": 0.0,
                           "residual": 0.0, "dissolve": d["dur"]})
    return dedupe(merged), dissolves


def refine_cut(media: Media, t0: float, span: float = 0.6) -> dict:
    """Re-decode the native frames around a candidate and find the true boundary."""
    start = max(0.0, t0 - span)
    frames = []
    for t, rgb in iter_frames(media, media.fps, F.W, F.H, start=start, end=min(media.duration, t0 + span)):
        frames.append((t, F.frame_features(t, rgb)))
    best = None
    for a, b in zip(frames, frames[1:]):
        m = F.estimate_motion(a[1]["gray"], b[1]["gray"])
        hd = F.hist_distance(a[1]["hist"], b[1]["hist"])
        s = 0.65 * m["residual"] + 0.35 * hd
        if best is None or s > best["s"]:
            best = {"s": s, "a": a, "b": b, "m": m, "hd": hd}
    if best is None:
        return {"t": t0, "type": "unknown", "confidence": 0.0}
    # dissolve / fade detection: widened band of moderate change
    sev = []
    for a, b in zip(frames, frames[1:]):
        mm = F.estimate_motion(a[1]["gray"], b[1]["gray"])
        sev.append(mm["residual"] + F.hist_distance(a[1]["hist"], b[1]["hist"]))
    sev = np.array(sev)
    hot = int((sev > sev.max() * 0.45).sum())
    lum = [f[1]["luma"] for f in frames]
    kind = "hard_cut"
    if hot >= max(6, int(0.25 * len(sev))):
        kind = "dissolve"
    if min(lum) < 0.04 or max(lum) > 0.97:
        kind = "fade"
    return {
        "t": round(best["b"][0], 3),
        "type": kind,
        "confidence": round(min(1.0, 0.4 + best["s"]), 2),
        "residual": round(float(best["m"]["residual"]), 4),
        "hist_dist": round(float(best["hd"]), 3),
        "spread_frames": int(hot),
    }


def camera_model(motions: list[dict], fps: float, feats: list[dict] | None = None,
                 ends: tuple | None = None) -> dict:
    """Classify the global motion of one shot.

    Translation and scale are separated by fitting a 9-block displacement field
    on every frame pair (features.fit_affine), then accumulating:
      * sum of log(1+k) is the true scale change of the shot
      * mean content velocity is the pan/tilt speed in px per second
    Convention, calibrated on a known pan: content moving left (vx > 0) means
    the camera panned right.
    """
    lum = [f["luma"] for f in feats] if feats else []
    dark = float(np.mean([1.0 if x < 0.09 else 0.0 for x in lum])) if lum else 0.0
    if not motions:
        return {"type": "static", "confidence": 0.3, "method": "no_motion"}

    keep = [m for m in motions if m.get("peak", 99) > 3.0]
    if len(keep) < max(2, len(motions) // 3):
        return {"type": "fade_or_low_signal", "confidence": 0.5,
                "note": "motion could not be measured on most frames"}

    n = len(keep)
    dur = max(1e-6, n / fps)
    dx = np.array([m["dx"] for m in keep])
    dy = np.array([m["dy"] for m in keep])
    ks = np.array([m.get("k", 0.0) for m in keep])
    txs = np.array([m.get("tx", m["dx"]) for m in keep])
    tys = np.array([m.get("ty", m["dy"]) for m in keep])

    lk = np.log(np.clip(1 + ks, 1e-3, 1e3))
    if len(lk) >= 5:                                # reject pairs that straddle an event
        med = float(np.median(lk))
        mad = float(np.median(np.abs(lk - med))) + 1e-3
        lk = lk[np.abs(lk - med) < max(0.04, 5 * mad)]
    sumlog = float(lk.sum())
    zoom_total = float(math.exp(sumlog))
    zoom_per_s = sumlog / dur
    vx, vy = float(np.median(txs) * fps), float(np.median(tys) * fps)
    speed = math.hypot(vx, vy)
    jitter = float((np.abs(np.diff(dx)).mean() + np.abs(np.diff(dy)).mean()) * fps) if n > 1 else 0.0
    ramp = float(np.polyfit(np.arange(n), np.abs(dx) + np.abs(dy), 1)[0] * fps) if n > 3 else 0.0

    kind = "static"
    if abs(sumlog) > 0.10 and speed < 90:            # 10%+ scale change is a move
        kind = "push_in" if zoom_total < 1 else "pull_out"
    elif speed > 3.0:
        if abs(vx) >= abs(vy):
            kind = "pan_right" if vx > 0 else "pan_left"
        else:
            kind = "tilt_down" if vy > 0 else "tilt_up"
        if speed > 320:
            kind = "whip"
    if kind == "static" and jitter > 25:
        kind = "handheld"

    return {
        "type": kind,
        "px_per_s": [round(vx, 1), round(vy, 1)],
        "speed_px_s": round(speed, 1),
        "zoom_total": round(zoom_total, 3),
        "zoom_rate_per_s": round(zoom_per_s, 4),
        "scale_evidence": round(sumlog, 4),
        "jitter_px_s": round(jitter, 1),
        "accel_px_s2": round(ramp, 2),
        "dark_frames": round(dark, 2),
        "confidence": round(min(0.95, 0.55 + 0.4 * min(1.0, abs(sumlog) * 3 + speed / 200)), 2),
        "method": "pairwise_affine",
    }


def overlay_score(feats: list[dict]) -> dict:
    """Text/graphic overlay proxy: dense edges in a horizontal band that do not
    move with the rest of the frame."""
    if len(feats) < 4:
        return {"present": False, "confidence": 0.0}
    edges = np.array([f["edge"] for f in feats])
    return {"present": bool(edges.std() / (edges.mean() + 1e-6) < 0.12 and edges.mean() > 0.06),
            "edge_mean": round(float(edges.mean()), 4),
            "confidence": 0.35}


def shot_events(feats: list[dict], motions: list[dict], fps: float) -> list[dict]:
    """Inside one shot: what happened, in order, with times."""
    ev = []
    if not motions:
        return ev
    mag = np.array([math.hypot(m["dx"], m["dy"]) * fps for m in motions])   # px/s
    if len(mag) > 3:
        med = float(np.median(mag)) + 1e-6
        hot = mag > max(60.0, med * 2.5)
        i = 0
        while i < len(hot):
            if hot[i]:
                j = i
                while j < len(hot) and hot[j]:
                    j += 1
                ev.append({"t": motions[i]["t"], "dur": round((j - i) / fps, 2),
                           "kind": "motion_burst", "peak_px_s": round(float(mag[i:j].max()), 1)})
                i = j
            else:
                i += 1
    z = np.log(np.clip(1 + np.array([m.get("k", 0.0) for m in motions]), 1e-3, 1e3))
    if len(z) > 4:
        total = float(np.median(z) * len(z))
        if total < -0.05:
            ev.append({"t": motions[0]["t"], "dur": round(len(z) / fps, 2),
                       "kind": "zoom_in", "strength": round(-total, 3)})
        elif total > 0.05:
            ev.append({"t": motions[0]["t"], "dur": round(len(z) / fps, 2),
                       "kind": "zoom_out", "strength": round(total, 3)})
    luma = np.array([f["luma"] for f in feats])
    if len(luma) > 8:
        d = np.diff(luma)
        if np.abs(d).max() > 0.08:
            k = int(np.argmax(np.abs(d)))
            ev.append({"t": feats[k]["t"], "kind": "light_change", "delta": round(float(d[k]), 3)})
        if luma[0] > 0.12 and luma[-1] < 0.06:
            ev.append({"t": feats[-1]["t"], "kind": "fade_to_black"})
    return sorted(ev, key=lambda e: e["t"])


# ------------------------------------------------------------------ assembly
def analyze(path: str, verbose: bool = True) -> dict:
    media = probe(path)
    if verbose:
        print(f"[refintel] {media.path} {media.width}x{media.height} "
              f"{media.fps:.3f}fps {media.duration:.2f}s audio={media.has_audio}", flush=True)

    feats, motions = coarse_pass(media)
    if verbose:
        print(f"[refintel] coarse frames={len(feats)} pairs={len(motions)}", flush=True)

    series = _change_series(motions, feats)
    cands, _dissolves = _cut_candidates(series)
    cuts = []
    for c in cands:
        r = refine_cut(media, c["t"])
        if c.get("dissolve"):
            r["type"] = "dissolve"
            r["t"] = c["t"]
            r["dissolve_dur"] = c["dissolve"]
            r["confidence"] = max(r.get("confidence", 0), 0.6)
        if r.get("confidence", 0) >= 0.45:
            cuts.append(r)
    cuts.sort(key=lambda c: c["t"])
    if verbose:
        print(f"[refintel] cuts={len(cuts)}", flush=True)

    audio = analyze_audio(decode_audio(media))

    edges = [c["t"] + c.get("dissolve_dur", 0.0) for c in cuts]
    bounds = [0.0] + edges + [media.duration]
    shots = []
    for i in range(len(bounds) - 1):
        t_in, t_out = bounds[i], bounds[i + 1]
        sf = [f for f in feats if t_in <= f["t"] < t_out]
        inset = 1.5 / COARSE_FPS                       # the pair straddling the cut lies
        sm = [m for m in motions if t_in + inset < m["t"] < t_out - inset / 2] or \
             [m for m in motions if t_in <= m["t"] < t_out]
        if not sf:
            continue
        outro = cuts[i] if i < len(cuts) else None
        intro = cuts[i - 1] if i > 0 else None
        ends = (sf[0].get("gray"), sf[-1].get("gray")) if sf else None
        cam = camera_model(sm, COARSE_FPS, feats=sf, ends=ends)
        ov = overlay_score(sf)
        events = shot_events(sf, sm, COARSE_FPS)
        hue = Counter(np.round(np.array([f["luma"] for f in sf]), 2).tolist()).most_common(1)[0][0]
        shots.append({
            "shot": i + 1,
            "t_in": round(t_in, 3), "t_out": round(t_out, 3),
            "dur": round(t_out - t_in, 3),
            "in_transition": intro["type"] if intro else "start",
            "out_transition": outro["type"] if outro else "end",
            "camera": cam,
            "framing_energy": round(float(np.mean([f["edge"] for f in sf])), 4),
            "colorfulness": round(float(np.mean([f["color"] for f in sf])), 2),
            "luma_mean": round(float(np.mean([f["luma"] for f in sf])), 3),
            "luma_key": hue,
            "saliency_path": [[round(f["salx"], 3), round(f["saly"], 3)] for f in sf[::max(1, len(sf) // 6)]],
            "overlay": ov,
            "events": events,
            "audio": {
                "db_in": _db_at(audio, t_in + 0.15),
                "db_mid": _db_at(audio, (t_in + t_out) / 2),
                "db_out": _db_at(audio, t_out - 0.15),
                "onsets_in_shot": [o for o in audio.get("onsets", []) if t_in <= o < t_out][:12],
            },
            "continuity_to_next": None,
        })

    # continuity between shots: does the viewer keep their bearings?
    for a, b in zip(shots, shots[1:]):
        da = np.array([a["luma_mean"], a["colorfulness"], a["framing_energy"]])
        db = np.array([b["luma_mean"], b["colorfulness"], b["framing_energy"]])
        dist = float(np.linalg.norm(da - db) / (np.linalg.norm(da) + np.linalg.norm(db) + 1e-6))
        sa, sb = a["saliency_path"][-1], b["saliency_path"][0]
        jump = float(math.hypot(sa[0] - sb[0], sa[1] - sb[1]))
        a["continuity_to_next"] = {
            "photometric_distance": round(dist, 3),
            "saliency_jump": round(jump, 3),
            "read": ("match_cut_candidate" if dist < 0.12 and jump < 0.12 else
                     "continuous" if dist < 0.35 else "deliberate_break"),
            "motion_carries": a["camera"]["type"].split("_")[0] == b["camera"]["type"].split("_")[0],
        }

    # sound bridges: an onset near a cut where the level does not drop
    bridges = []
    for c in cuts:
        t = c["t"]
        before, after = _db_at(audio, t - 0.25), _db_at(audio, t + 0.25)
        near = [o for o in audio.get("onsets", []) if abs(o - t) <= 0.6]
        bridges.append({"t": t, "level_delta_db": round(after - before, 1),
                        "onset_within_0.6s": bool(near),
                        "bridge": bool(near and abs(after - before) < 3.0)})

    return {
        "media": media.as_dict(),
        "analysis": {
            "coarse_fps": COARSE_FPS,
            "cuts": cuts,
            "shots": shots,
            "audio": {k: v for k, v in audio.items() if k != "rms_db"},
            "sound_bridges": bridges,
            "structure": {
                "shots": len(shots),
                "mean_shot_s": round(float(np.mean([s["dur"] for s in shots])), 2) if shots else 0,
                "cut_rate_per_min": round(len(cuts) / max(1e-6, media.duration / 60), 1) if shots else 0,
                "camera_mix": dict(Counter(s["camera"]["type"] for s in shots)),
                "transition_mix": dict(Counter(c["type"] for c in cuts)),
            },
        },
        "features_serialized": F.strip_gray(feats),
    }

"""
features.py — per-frame perception primitives.

The point of this module is to answer, for any two consecutive frames:
  * did the *content* change, or did the *camera* move?
That distinction is what separates a cut from a pan, and a pan from a whip.

All measurements are deliberately small (320x180 grey) so a 10-minute reference
analyses in a few minutes on two cores.
"""
from __future__ import annotations

import math

import numpy as np

W, H = 320, 180


def to_gray(rgb: np.ndarray) -> np.ndarray:
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return (0.299 * r + 0.587 * g + 0.114 * b).astype(np.float32) / 255.0


def downsample(gray: np.ndarray, w: int = W, h: int = H) -> np.ndarray:
    """Area-average to (h, w) — cheap and alias-resistant."""
    hh, ww = gray.shape
    ys = np.linspace(0, hh, h + 1).astype(int)
    xs = np.linspace(0, ww, w + 1).astype(int)
    out = np.empty((h, w), np.float32)
    for i in range(h):
        rows = gray[ys[i]:max(ys[i] + 1, ys[i + 1])]
        if rows.size == 0:
            out[i] = 0
            continue
        for j in range(w):
            blk = rows[:, xs[j]:max(xs[j] + 1, xs[j + 1])]
            out[i, j] = blk.mean() if blk.size else 0.0
    return out


def _prep(g: np.ndarray) -> np.ndarray:
    g = g - g.mean()
    win = np.outer(np.hanning(g.shape[0]), np.hanning(g.shape[1])).astype(np.float32)
    return g * win


def phase_shift(a: np.ndarray, b: np.ndarray):
    """Translation that maps b onto a, in pixels, plus correlation peak."""
    A = np.fft.rfft2(_prep(a))
    B = np.fft.rfft2(_prep(b))
    R = A * np.conj(B)
    R /= np.abs(R) + 1e-9
    r = np.fft.irfft2(R, s=a.shape)
    dy, dx = np.unravel_index(int(np.argmax(r)), r.shape)
    if dy > a.shape[0] // 2:
        dy -= a.shape[0]
    if dx > a.shape[1] // 2:
        dx -= a.shape[1]
    peak = float(r.max() / (r.std() + 1e-9))
    return float(dx), float(dy), peak


def _shift(img: np.ndarray, dx: float, dy: float) -> np.ndarray:
    """Integer shift with edge padding (we only need integer accuracy here)."""
    out = np.full_like(img, float(img.mean()))
    dx, dy = int(round(dx)), int(round(dy))
    h, w = img.shape
    ys0, ys1 = max(0, dy), min(h, h + dy)
    xs0, xs1 = max(0, dx), min(w, w + dx)
    if ys1 <= ys0 or xs1 <= xs0:
        return out
    out[ys0:ys1, xs0:xs1] = img[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return out


def _resize(img: np.ndarray, s: float) -> np.ndarray:
    if abs(s - 1.0) < 1e-3:
        return img
    h, w = img.shape
    nh, nw = max(8, int(h / s)), max(8, int(w / s))
    ys = np.clip((np.arange(nh) * h / nh).astype(int), 0, h - 1)
    xs = np.clip((np.arange(nw) * w / nw).astype(int), 0, w - 1)
    small = img[ys][:, xs]
    ys2 = np.clip((np.arange(h) * nh / h).astype(int), 0, nh - 1)
    xs2 = np.clip((np.arange(w) * nw / w).astype(int), 0, nw - 1)
    return small[ys2][:, xs2]


ZOOMS = (0.94, 0.97, 1.0, 1.03, 1.06)


def estimate_motion(a: np.ndarray, b: np.ndarray) -> dict:
    """Global motion between two grey frames.

    Returns dx/dy (pixels; positive dx = content moved left = camera moved right),
    a zoom factor s applied to b to match a (s < 1 => content grew => push in),
    the correlation peak, and `residual`: the mean absolute difference that
    motion cannot explain. A hard cut has a high residual for every s.
    """
    yy, xx = 8, 12
    zero = float(np.abs(a[yy:-yy, xx:-xx] - b[yy:-yy, xx:-xx]).mean())
    if zero < 0.004:                       # identical content: no motion to find
        return {"dx": 0.0, "dy": 0.0, "zoom": 1.0, "peak": 999.0, "residual": zero}
    best = None
    for s in ZOOMS:
        bb = _resize(b, s)
        dx, dy, peak = phase_shift(a, bb)
        shifted = _shift(bb, dx, dy)
        resp = float(np.abs(a[yy:-yy, xx:-xx] - shifted[yy:-yy, xx:-xx]).mean())
        # prefer the simplest explanation: penalise unneeded scaling
        score = resp * (1.0 + 0.6 * abs(math.log(s)))
        if best is None or score < best[0]:
            best = (score, s, dx, dy, peak, resp)
    _, s, dx, dy, peak, resp = best
    return {"dx": dx, "dy": dy, "zoom": s, "peak": peak, "residual": resp}


def block_field(a: np.ndarray, b: np.ndarray, gx: int = 3, gy: int = 3) -> list[dict]:
    """Local displacement on a 3x3 grid — the raw material for pan vs zoom."""
    h, w = a.shape
    out = []
    for j in range(gy):
        for i in range(gx):
            y0, y1 = j * h // gy, (j + 1) * h // gy
            x0, x1 = i * w // gx, (i + 1) * w // gx
            pad = 14
            ya, yb = max(0, y0 - pad), min(h, y1 + pad)
            xa, xb = max(0, x0 - pad), min(w, x1 + pad)
            dx, dy, pk = phase_shift(a[ya:yb, xa:xb], b[ya:yb, xa:xb])
            out.append({"rx": (x0 + x1) / 2 - w / 2, "ry": (y0 + y1) / 2 - h / 2,
                        "dx": dx, "dy": dy, "peak": pk})
    return out


def fit_affine(field: list[dict]) -> dict:
    """Fit dx = tx + k*rx, dy = ty + k*ry.  k > 0 means the content is expanding."""
    A, B = [], []
    for f in field:
        if f["peak"] < 4:
            continue
        A.append([1, 0, f["rx"]]); B.append(f["dx"])
        A.append([0, 1, f["ry"]]); B.append(f["dy"])
    if len(A) < 4:
        return {"tx": 0.0, "ty": 0.0, "k": 0.0, "blocks": 0}
    sol, *_ = np.linalg.lstsq(np.array(A, float), np.array(B, float), rcond=None)
    return {"tx": float(sol[0]), "ty": float(sol[1]), "k": float(sol[2]), "blocks": len(A) // 2}


def color_hist(gray: np.ndarray, rgb: np.ndarray | None = None, bins: int = 24) -> np.ndarray:
    h, _ = np.histogram(gray, bins=bins, range=(0, 1))
    v = h.astype(np.float32)
    v /= v.sum() + 1e-9
    return v


def hist_distance(a: np.ndarray, b: np.ndarray) -> float:
    return float(0.5 * np.abs(a - b).sum())


def edge_density(gray: np.ndarray) -> float:
    gx = np.abs(np.diff(gray, axis=1)).mean()
    gy = np.abs(np.diff(gray, axis=0)).mean()
    return float(gx + gy)


def colorfulness(rgb: np.ndarray) -> float:
    """Hasler & Süsstrunk metric on 0..255 input."""
    r, g, b = rgb[..., 0].astype(np.float32), rgb[..., 1].astype(np.float32), rgb[..., 2].astype(np.float32)
    rg, yb = r - g, 0.5 * (r + g) - b
    return float(np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2))


def saliency(rgb: np.ndarray) -> tuple[float, float]:
    """Centre of visual weight (0..1, 0..1) from colour + edge contrast."""
    g = to_gray(rgb)
    gx = np.zeros_like(g)
    gy = np.zeros_like(g)
    gx[:, 1:-1] = np.abs(g[:, 2:] - g[:, :-2])
    gy[1:-1] = np.abs(g[2:] - g[:-2])
    w = gx + gy
    ys, xs = np.mgrid[0:g.shape[0], 0:g.shape[1]]
    tot = w.sum() + 1e-9
    return float((w * xs).sum() / tot / g.shape[1]), float((w * ys).sum() / tot / g.shape[0])


def block_change(a: np.ndarray, b: np.ndarray, motion: dict, gx: int = 8, gy: int = 5):
    """Which screen regions changed for reasons other than camera motion."""
    bb = _shift(_resize(b, motion["zoom"]), motion["dx"], motion["dy"])
    d = np.abs(a - bb)
    h, w = d.shape
    out = []
    for j in range(gy):
        row = []
        for i in range(gx):
            blk = d[j * h // gy:(j + 1) * h // gy, i * w // gx:(i + 1) * w // gx]
            row.append(round(float(blk.mean()), 4))
        out.append(row)
    return out


def frame_features(t: float, rgb: np.ndarray) -> dict:
    g = downsample(to_gray(rgb))
    sx, sy = saliency(rgb)
    return {
        "t": round(t, 3),
        "luma": round(float(g.mean()), 4),
        "edge": round(edge_density(g), 4),
        "color": round(colorfulness(rgb), 2),
        "hist": color_hist(g),
        "salx": round(sx, 4), "saly": round(sy, 4),
        "gray": g,
    }


def strip_gray(feats: list[dict]) -> list[dict]:
    return [{k: v for k, v in f.items() if k != "gray"} | {"hist": f["hist"].round(4).tolist()}
            for f in feats]


def load_strip(serialized: list[dict]) -> list[dict]:
    return [d | {"hist": np.array(d["hist"], np.float32)} for d in serialized]

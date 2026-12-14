"""Junction compiler: how one shot becomes the next.

The vision is a film that flows — where an edit is motivated by something the
viewer can *see* (a moving subject, a matched shape, a camera direction, a
change of world), not by an effect applied because a transition was due.

This module therefore measures the boundary between two shots and *then* picks
a transition, recording the measurement that justified it. A hard cut is the
default: most junctions should be cuts, and every other transition has to earn
itself from a number.

Nothing here is a "look": the transitions are geometric operations on the two
frame buffers (slide with motion blur, scaled cross-fade, iris on a matched
subject, luminance dip), so they work for any two shots the engine can render.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

# a transition that changes the world (different set, time jump) must be declared
WORLD_CHANGE = "world"


# --------------------------------------------------------------------------- measuring
def _luma(rgb: np.ndarray) -> np.ndarray:
    return rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722


def _components(mask: np.ndarray) -> list[tuple[int, float, float, float]]:
    """Connected bright blobs: (area, cx, cy, mean fill) in normalised units.

    Pooling every bright pixel of a frame gives a centroid that sits between two
    unrelated objects — "the subject" then means nothing. The subject has to be
    one blob for a match cut to be meaningful.
    """
    height, width = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    blobs: list[tuple[int, float, float, float]] = []
    for y in range(height):
        for x in range(width):
            if not mask[y, x] or seen[y, x]:
                continue
            stack = [(y, x)]
            seen[y, x] = True
            pixels: list[tuple[int, int]] = []
            while stack:
                cy, cx = stack.pop()
                pixels.append((cy, cx))
                for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                    if 0 <= ny < height and 0 <= nx < width and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
            ys = np.array([p[0] for p in pixels], dtype=np.float32)
            xs = np.array([p[1] for p in pixels], dtype=np.float32)
            area = len(pixels)
            blobs.append((area,
                          float(xs.mean() / max(1, width - 1)),
                          float(ys.mean() / max(1, height - 1)),
                          float(area) / max(1, height * width)))
    return blobs


def _subject(rgb: np.ndarray) -> tuple[float, float, float, float]:
    """Centre, radius and confidence of the frame's main bright *object*.

    This is where a viewer's eye is: the practical light, the glowing object, the
    lit face. A frame without such a mass (flat wall, empty sky) reports
    confidence 0, so no transition can claim "the subject continues" without one.
    """
    luma = _luma(rgb.astype(np.float32) / 255.0)
    median = float(np.median(luma))
    peak = float(luma.max())
    threshold = median + 0.62 * max(0.0, peak - median)
    mask = luma >= max(threshold, 1e-4)
    if not mask.any() or float(mask.mean()) < 0.0003:
        return (0.5, 0.5, 0.0, 0.0)

    # work on a downsampled mask: components are about layout, not pixels
    step = max(1, int(max(mask.shape) // 128))
    small = mask[::step, ::step]
    blobs = _components(small)
    if not blobs:
        return (0.5, 0.5, 0.0, 0.0)
    area, cx, cy, share = max(blobs, key=lambda blob: blob[3])
    if share > 0.45:
        return (cx, cy, 0.0, 0.0)
    radius = float(np.sqrt(share / np.pi))
    confidence = min(1.0, max(0.0, (threshold / (median + 1e-6) - 1.5) / 4.0))
    return (cx, cy, radius, confidence)


def _motion(frames: Sequence[np.ndarray]) -> tuple[float, float, float]:
    """Screen-space motion of the subject across a run of frames.

    A bright object moving is the strongest, cheapest evidence that the shot has
    a direction; a global correlation over a mostly-empty frame is not.
    """
    if len(frames) < 2:
        return (0.0, 0.0, 0.0)
    starts = [_subject(frames[-2]), _subject(frames[-1])]
    confidence = min(starts[0][3], starts[1][3])
    if confidence <= 0.0:
        return (0.0, 0.0, 0.0)
    return (starts[1][0] - starts[0][0], starts[1][1] - starts[0][1], confidence)


def boundary_features(shot_a: "ShotRender", shot_b: "ShotRender") -> dict[str, Any]:
    """Everything the compiler is allowed to know about a junction."""
    tail = shot_a.frames[-1]
    head = shot_b.frames[0]
    motion_a = _motion(shot_a.frames)
    motion_b = _motion(shot_b.frames)
    subject_a = _subject(tail)
    subject_b = _subject(head)
    luma_a = float(_luma(tail.astype(np.float32) / 255.0).mean())
    luma_b = float(_luma(head.astype(np.float32) / 255.0).mean())
    colour_a = tail.astype(np.float32).mean(axis=(0, 1)) / 255.0
    colour_b = head.astype(np.float32).mean(axis=(0, 1)) / 255.0
    shape_distance = float(np.hypot(subject_a[0] - subject_b[0], subject_a[1] - subject_b[1]))
    radius_ratio = (subject_b[2] / subject_a[2]) if subject_a[2] > 1e-4 else 0.0
    frame_distance = float(np.abs(tail.astype(np.float32) - head.astype(np.float32)).mean() / 255.0)
    return {
        "frame_distance": frame_distance,
        "motion": motion_a,
        "motion_b": motion_b,
        "subject_a": subject_a,
        "subject_b": subject_b,
        "subject_distance": shape_distance,
        "radius_ratio": radius_ratio,
        "luma": (luma_a, luma_b),
        "colour_shift": float(np.abs(colour_a - colour_b).mean()),
        "world_change": shot_a.world != shot_b.world,
    }


# --------------------------------------------------------------------------- choosing
@dataclass
class Transition:
    kind: str
    frames: int
    reason: dict[str, Any]

    def as_dict(self) -> dict[str, Any]:
        return {"kind": self.kind, "frames": self.frames, "reason": self.reason}


def candidates(features: dict[str, Any], *, fps: int = 24) -> list[Transition]:
    """Every transition the measurements actually support, most specific first.

    A cut is always available as the last resort; nothing else is added unless a
    number justifies it.
    """
    motion = features["motion"]
    motion_b = features["motion_b"]
    subject_distance = features["subject_distance"]
    radius_ratio = features["radius_ratio"]
    luma_delta = abs(features["luma"][0] - features["luma"][1])
    found: list[Transition] = []

    # Two frames that are already continuous need no bridge at all: blending them
    # is work the eye cannot see, and a cut is what an editor would do.
    if features.get("frame_distance", 1.0) < 0.02:
        found.append(Transition("cut", 0,
                                {"rule": "frames already continuous",
                                 "frame_distance": round(float(features["frame_distance"]), 4)}))

    if (subject_distance < 0.12 and 0.6 <= radius_ratio <= 1.7
            and features["subject_a"][2] > 0.01
            and features["subject_a"][3] > 0.3 and features["subject_b"][3] > 0.3):
        found.append(Transition("match_shape", max(6, fps // 3),
                                {"rule": "subject continuity",
                                 "subject_distance": round(subject_distance, 4),
                                 "radius_ratio": round(radius_ratio, 3),
                                 "centre": [round(features["subject_a"][0], 3),
                                            round(features["subject_a"][1], 3)]}))

    length_a = float(np.hypot(*motion[:2]))
    length_b = float(np.hypot(*motion_b[:2]))
    cosine = ((motion[0] * motion_b[0] + motion[1] * motion_b[1]) / (length_a * length_b)
              if length_a > 1e-6 and length_b > 1e-6 else -1.0)
    if (motion[2] > 0.3 and motion_b[2] > 0.3 and length_a > 0.004 and length_b > 0.004
            and cosine > 0.5):
        found.append(Transition("whip", max(5, fps // 6),
                                {"rule": "aligned motion",
                                 "motion_a": [round(value, 4) for value in motion[:2]],
                                 "motion_b": [round(value, 4) for value in motion_b[:2]],
                                 "cosine": round(cosine, 3)}))

    if radius_ratio >= 1.8 or (0.0 < radius_ratio <= 0.55):
        found.append(Transition("zoom", max(8, fps // 3),
                                {"rule": "scale progression",
                                 "radius_ratio": round(radius_ratio, 3),
                                 "direction": "in" if radius_ratio >= 1.0 else "out"}))

    if features["world_change"] and luma_delta > 0.06:
        found.append(Transition("dip", max(10, fps // 3),
                                {"rule": "world change",
                                 "luma": [round(value, 3) for value in features["luma"]],
                                 "colour_shift": round(float(features["colour_shift"]), 3)}))

    cut = Transition("cut", 0, {"rule": "no measurable relationship",
                                "subject_distance": round(subject_distance, 4),
                                "colour_shift": round(float(features["colour_shift"]), 4)})
    found.append(cut)
    return found


def choose_transition(features: dict[str, Any], *, fps: int = 24, previous: str | None = None) -> Transition:
    """Pick a transition *and* the evidence for it.

    Order matters: the most specific visual relationship wins, and a plain cut is
    what remains when nothing about the two frames actually matches. If the top
    choice repeats the previous junction and a second relationship is also true,
    the second one is used and the repeat is recorded — the same flourish twice in
    a row reads as a template.
    """
    options = candidates(features, fps=fps)
    choice = options[0]
    if previous is not None and choice.kind == previous and len(options) > 1:
        alternative = options[1]
        alternative.reason = dict(alternative.reason)
        alternative.reason["repeat_avoidance"] = True
        alternative.reason["instead_of"] = choice.kind
        if alternative.kind == "cut":
            alternative.reason["rule"] = f"cut chosen to avoid a second {choice.kind}"
        return alternative
    if previous is not None and choice.kind == previous:
        choice.reason = dict(choice.reason)
        choice.reason["repeat"] = True
    return choice


# --------------------------------------------------------------------------- rendering
def _ease(u: float) -> float:
    u = min(1.0, max(0.0, u))
    return u * u * (3.0 - 2.0 * u)


def _motion_blur(frame: np.ndarray, dx: int, dy: int, samples: int = 5) -> np.ndarray:
    """Smear a frame along a direction — the visual language of a whip pan."""
    out = np.zeros_like(frame, dtype=np.float32)
    for index in range(samples):
        weight = (index + 1) / samples
        out += np.roll(np.roll(frame.astype(np.float32), int(round(dy * weight)), axis=0),
                       int(round(dx * weight)), axis=1)
    return np.clip(out / samples, 0, 255).astype(np.uint8)


def _zoom_frame(frame: np.ndarray, scale: float) -> np.ndarray:
    """Nearest-neighbour zoom about the frame centre (no resampling dependency)."""
    height, width = frame.shape[:2]
    ys = np.clip(((np.arange(height) - height / 2) / scale + height / 2).astype(np.int32), 0, height - 1)
    xs = np.clip(((np.arange(width) - width / 2) / scale + width / 2).astype(np.int32), 0, width - 1)
    return frame[ys][:, xs]


def render_transition(start: np.ndarray, end: np.ndarray, transition: Transition) -> list[np.ndarray]:
    """The frames that sit *between* two shots. Returns [] for a hard cut."""
    kind, count = transition.kind, transition.frames
    if kind == "cut" or count <= 0:
        return []
    height, width = start.shape[:2]
    frames: list[np.ndarray] = []

    if kind == "whip":
        direction = transition.reason.get("motion_b", [0.25, 0.0])
        shift_x = int(round(np.clip(direction[0], -0.5, 0.5) * width * 1.4)) or width // 6
        shift_y = int(round(np.clip(direction[1], -0.5, 0.5) * height * 1.4))
        for index in range(count):
            u = _ease((index + 1) / (count + 1))
            canvas = np.zeros_like(start, dtype=np.float32)
            offset_a = int(round(-shift_x * u))
            offset_b = int(round(shift_x * (1 - u)))
            a = _motion_blur(start, int(round(shift_x / count)), int(round(shift_y / count)))
            b = end
            canvas += np.roll(a, offset_a, axis=1) * (1.0 - u)
            canvas += np.roll(b, offset_b, axis=1) * u
            if shift_y:
                canvas = np.roll(canvas, int(round(shift_y * (0.5 - u))), axis=0)
            frames.append(np.clip(canvas, 0, 255).astype(np.uint8))
        return frames

    if kind == "zoom":
        scale_end = 1.0 if transition.reason.get("direction") == "out" else 2.2
        for index in range(count):
            u = _ease((index + 1) / (count + 1))
            scale = 1.0 + (scale_end - 1.0) * u
            a = _zoom_frame(start, scale)
            b = _zoom_frame(end, max(0.35, 1.0 / (1.0 + (scale_end - 1.0) * (1.0 - u))))
            blended = a.astype(np.float32) * (1.0 - u) + b.astype(np.float32) * u
            frames.append(np.clip(blended, 0, 255).astype(np.uint8))
        return frames

    if kind == "match_shape":
        centre = transition.reason.get("centre", [0.5, 0.5])
        cx, cy = int(centre[0] * (width - 1)), int(centre[1] * (height - 1))
        yy, xx = np.mgrid[0:height, 0:width]
        distance = np.hypot(xx - cx, yy - cy)
        max_radius = float(np.hypot(max(cx, width - cx), max(cy, height - cy)))
        for index in range(count):
            u = _ease((index + 1) / (count + 1))
            radius = max_radius * u
            mask = np.clip((radius - distance) / max(1.0, max_radius * 0.12), 0.0, 1.0)[..., None]
            frames.append((start * mask + end * (1.0 - mask)).astype(np.uint8))
        return frames

    if kind == "dip":
        for index in range(count):
            u = (index + 1) / (count + 1)
            if u <= 0.5:
                k = u / 0.5
                frames.append((start.astype(np.float32) * (1 - k)).astype(np.uint8))
            else:
                k = (u - 0.5) / 0.5
                frames.append((end.astype(np.float32) * k).astype(np.uint8))
        return frames

    raise ValueError(f"unknown transition kind: {kind}")


# --------------------------------------------------------------------------- assembling
@dataclass
class ShotRender:
    """A rendered shot: frames plus the facts the compiler uses to judge junctions."""
    name: str
    frames: list[np.ndarray]
    fps: int
    camera: dict[str, Any] = field(default_factory=dict)
    world: str = ""


@dataclass
class Film:
    frames: list[np.ndarray]
    fps: int
    junctions: list[dict[str, Any]]

    @property
    def seconds(self) -> float:
        return len(self.frames) / float(self.fps)


def assemble(shots: Sequence[ShotRender], *, fps: int = 24) -> Film:
    """Stitch shots into one film, compiling every junction from measurements."""
    if not shots:
        raise ValueError("assemble needs at least one shot")
    frames: list[np.ndarray] = list(shots[0].frames)
    junctions: list[dict[str, Any]] = []
    previous_kind: str | None = None
    for previous, following in zip(shots, shots[1:]):
        features = boundary_features(previous, following)
        transition = choose_transition(features, fps=fps, previous=previous_kind)
        previous_kind = transition.kind
        bridge = render_transition(previous.frames[-1], following.frames[0], transition)
        entry = transition.as_dict()
        entry.update({"from": previous.name, "to": following.name,
                      "features": {key: (value if not isinstance(value, tuple)
                                         else [round(float(v), 4) for v in value])
                                   for key, value in features.items()}})
        junctions.append(entry)
        frames.extend(bridge)
        frames.extend(following.frames)
    return Film(frames=frames, fps=fps, junctions=junctions)


def write_film(film: Film, output: str, *, audio: str | None = None, log=None) -> dict[str, Any]:
    """Encode an assembled film to H.264. Same encoder settings as the renderers."""
    import subprocess
    from pathlib import Path as _Path

    from video_engine.graphics.compositor import ffmpeg_binary

    ffmpeg = ffmpeg_binary()
    if not ffmpeg:
        raise RuntimeError("ffmpeg is not available")
    if not film.frames:
        raise ValueError("the film has no frames")
    height, width = film.frames[0].shape[:2]
    if width % 2 or height % 2:
        raise ValueError("h.264 needs even dimensions")
    destination = _Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)

    argv = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
            "-r", str(film.fps), "-i", "pipe:0"]
    if audio:
        argv += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    argv += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(destination)]

    process = subprocess.Popen(argv, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert process.stdin is not None
    try:
        for index, frame in enumerate(film.frames):
            process.stdin.write(np.ascontiguousarray(frame, dtype=np.uint8).tobytes())
            if log and index % max(1, len(film.frames) // 8) == 0:
                log(f"[edit] {index + 1}/{len(film.frames)}")
        process.stdin.close()
        error = process.stderr.read().decode("utf-8", "replace")
    finally:
        process.wait()
    if process.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {error.strip()[:400]}")
    return {"output": str(destination), "frames": len(film.frames), "fps": film.fps,
            "seconds": film.seconds, "width": width, "height": height,
            "bytes": destination.stat().st_size, "junctions": film.junctions}

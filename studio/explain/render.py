"""
render.py — the film factory.  A spec (JSON) goes in, an MP4 comes out.

    python -m studio.explain.render --spec studio/explain/specs/how_banks_work.json \
        --out /home/user/build/banks --still 4.0

    python -m studio.explain.render --spec ... --out ... --frames 450 --encode --audio

Nothing in here is specific to one film: layout comes from scenes.py, colour and
type from theme.py, content from the spec.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import bpy

from . import kit, scenes, theme as T

ROOT = Path(__file__).resolve().parents[2]


def _print_matrix(name, m):                       # pragma: no cover
    print(name, m)


# ------------------------------------------------------------------ helpers
def _bg_gradient(b, pal):
    """Vertical gradient behind everything — the 'studio wall'."""
    mat = bpy.data.materials.new("bg")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*pal["bg_bottom"], 1)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (*pal["bg_top"], 1)
    em = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    verts = [(-24, -14, 0), (24, -14, 0), (24, 14, 0), (-24, 14, 0)]
    me = bpy.data.meshes.new("bg")
    me.from_pydata(verts, [], [(0, 1, 2, 3)])
    me.update()
    me.materials.append(mat)
    ob = bpy.data.objects.new("bg", me)
    bpy.context.collection.objects.link(ob)
    ob.location = (0, 0, -1.2)
    return ob


def _chrome(b, pal, spec, fps, total_frames):
    """Series tag + progress bar. Same in every episode."""
    tag = b.text(spec.get("series", "THE ENGINE"), -8.0 + 0.05, 4.16, T.SIZE["micro"],
                 pal["dim"], z=0.3, align="LEFT", alpha=0.55)
    b.hide_window(tag, 0, total_frames)
    dot = b.rect(-8.0 + 0.05 + 0.16, 4.16, 0.09, 0.09, pal["accent"], z=0.3, radius=0.045, alpha=0.9)
    b.hide_window(dot, 0, total_frames)

    track = b.rect(-8.0, -4.34, 16.0, 0.028, pal["dim"], z=0.3, alpha=0.16, origin="left")
    b.hide_window(track, 0, total_frames)
    fill = b.rect(-8.0, -4.34, 16.0, 0.028, pal["accent"], z=0.31, alpha=0.85, origin="left")
    b.hide_window(fill, 0, total_frames)
    b.key_scale(fill, [(0, (0.001, 1, 1)), (total_frames, (1, 1, 1))])


def _wipe(b, pal, f_center, fps):
    """A graphic panel that hides the cut between two scenes."""
    tone = pal["panel2"] if "panel2" in pal else pal["bg_top"]
    r = b.rect(9.9, 0, 20.0, 10.4, tone, z=4.0)
    b.hide_window(r, int(f_center - 0.30 * fps), int(f_center + 0.34 * fps))
    b.key_loc(r, [(int(f_center - 0.30 * fps) - 1, (9.9, 0, 4.0)),
                  (int(f_center - 0.06 * fps), (0.0, 0, 4.0)),
                  (int(f_center + 0.03 * fps), (0.0, 0, 4.0)),
                  (int(f_center + 0.30 * fps), (-10.1, 0, 4.0))])
    bar = b.rect(0, -3.55, 20.0, 0.10, pal["accent"], z=4.1)
    b.hide_window(bar, int(f_center - 0.30 * fps), int(f_center + 0.34 * fps))
    b.key_loc(bar, [(int(f_center - 0.30 * fps) - 1, (9.9, -3.55, 4.1)),
                    (int(f_center - 0.06 * fps), (0.0, -3.55, 4.1)),
                    (int(f_center + 0.03 * fps), (0.0, -3.55, 4.1)),
                    (int(f_center + 0.30 * fps), (-10.1, -3.55, 4.1))])


# ------------------------------------------------------------------- build
def build(spec_path, samples=24, res=1.0):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    fps = spec.get("fps", 24)
    W = spec.get("width", 1920)
    H = spec.get("height", 1080)
    pal = T.palette(spec.get("palette", "ink"), spec.get("palette_overrides"))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.max_bounces = 2
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.use_denoising = os.environ.get("EXPL_NODENOISE") != "1"
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.render.resolution_x = W
    sc.render.resolution_y = H
    sc.render.resolution_percentage = int(res * 100)
    sc.render.fps = fps
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 30

    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (*pal["bg_bottom"], 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.0

    b = kit.Board(pal, fps)
    _bg_gradient(b, pal)

    # camera: 16 board units across, 16:9 -> exact fit at z = 16*60/36
    cd = bpy.data.cameras.new("cam")
    cd.lens = 60.0
    cd.sensor_width = 36.0
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam
    z0 = 16.0 * 60.0 / 36.0
    cam.location = (0, 0, z0)
    cam.rotation_euler = (0, 0, 0)

    total = spec["scenes"][-1]["t1"]
    total_frames = int(round(total * fps))
    _chrome(b, pal, spec, fps, total_frames)

    asset_dir = (Path(spec_path).parent / ".." / ".." / "assets" / "img").resolve()
    for s in spec["scenes"]:
        fn = scenes.BUILDERS.get(s["type"])
        if fn is None:
            raise SystemExit(f"unknown scene type: {s['type']}")
        before = set(bpy.context.scene.objects)
        if s["type"] == "photo":
            fn(b, s, pal, fps, asset_dir)
        else:
            fn(b, s, pal, fps)
        # each scene only exists inside its own window
        f0 = int(round(s["t0"] * fps))
        f1 = int(round(s["t1"] * fps))
        for ob in set(bpy.context.scene.objects) - before:
            if ob.get("auto_windowed"):
                continue                      # counters manage their own windows
            for fr, hidden in ((0, True), (max(0, f0 - 1), True), (f0, False),
                               (f1, False), (f1 + 1, True)):
                ob.hide_render = hidden
                ob.keyframe_insert("hide_render", frame=fr)

    # graphic wipes sit on top of the cut between scenes
    for i, s in enumerate(spec["scenes"]):
        if i > 0 and s.get("transition", "wipe") != "cut":
            _wipe(b, pal, s["t0"] * fps, fps)

    # a slow global push keeps the whole film alive
    b.key_loc(cam, [(0, (0.0, 0.0, z0)), (total_frames, (-0.45, 0.10, z0 * 0.965))])

    # bloom on the brightest accents only
    if os.environ.get("EXPL_NOGLARE") == "1":
        sc.frame_start = 0
        sc.frame_end = total_frames
        return sc, spec, total_frames
    sc.use_nodes = True
    nt = sc.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    rl = nt.nodes.new("CompositorNodeRLayers")
    gl = nt.nodes.new("CompositorNodeGlare")
    try:
        gl.glare_type = "FOG_GLOW"
    except Exception:
        pass
    gl.quality = "MEDIUM"
    gl.threshold = 1.0
    gl.size = 7
    gl.mix = -0.6
    cp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], cp.inputs["Image"])

    sc.frame_start = 0
    sc.frame_end = total_frames
    return sc, spec, total_frames


# -------------------------------------------------------------------- audio
def _audio(spec, fps, out_wav, score_fn=None):
    from . import audio
    audio.render_bed(spec, out_wav)


def _encode(frames_dir, wav, out_mp4, fps):
    ff = None
    try:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        ff = shutil.which("ffmpeg")
    if not ff:
        raise SystemExit("no ffmpeg available")
    cmd = [ff, "-y", "-framerate", str(fps), "-i", str(Path(frames_dir) / "f%04d.png")]
    if wav and Path(wav).exists():
        cmd += ["-i", str(wav)]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p"]
    if wav and Path(wav).exists():
        cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-movflags", "+faststart", str(out_mp4)]
    subprocess.run(cmd, check=True)


# --------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--still", type=float, default=None)
    ap.add_argument("--frames", type=int, default=None)
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--res", type=float, default=1.0)
    ap.add_argument("--encode", action="store_true")
    ap.add_argument("--audio", action="store_true")
    ap.add_argument("--mp4", default=None)
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sc, spec, total_frames = build(a.spec, a.samples, a.res)
    fps = spec.get("fps", 24)

    if a.still is not None:
        sc.frame_set(int(round(a.still * fps)))
        sc.render.filepath = str(out / f"still_{a.still:.1f}.png")
        bpy.ops.render.render(write_still=True)
        print("STILL", sc.render.filepath, flush=True)
        return

    n = a.frames if a.frames else total_frames
    for f in range(n):
        sc.frame_set(f)
        sc.render.filepath = str(out / f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        if f % 48 == 0:
            print("FRAME", f, flush=True)
    print("DONE", n, flush=True)

    if a.encode:
        wav = None
        if a.audio:
            wav = out / "score.wav"
            _audio(spec, fps, wav)
        mp4 = Path(a.mp4) if a.mp4 else out / (Path(a.spec).stem + ".mp4")
        _encode(out, wav, mp4, fps)
        print("MP4", mp4, flush=True)


if __name__ == "__main__":
    main()

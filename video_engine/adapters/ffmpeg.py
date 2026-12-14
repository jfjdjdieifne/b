"""FFmpeg/ffprobe adapter for deterministic assembly and media inspection.

ffprobe is preferred for inspection. When only the ffmpeg binary exists (common
in minimal sandboxes and some CI images) the stream banner is parsed instead and
the result is marked ``"source": "ffmpeg-banner"`` so callers never mistake the
approximation for a full ffprobe report.
"""
import json, os, re, shutil, subprocess
from .command import run_tool, ToolUnavailable

def concat_entries(inputs):
    """Render ffmpeg's concat-demuxer listing.

    Each entry MUST be terminated by a real newline. A literal backslash-n in
    the listing makes the demuxer treat every line as one malformed path, which
    silently breaks every multi-segment assembly.
    """
    lines = []
    for path in inputs:
        safe = os.path.abspath(path).replace("'", "'\\''")
        lines.append("file '" + safe + "'")
    return "\n".join(lines) + "\n"

class FFmpegAdapter:
    name="ffmpeg"
    def probe(self):
        ffmpeg=shutil.which("ffmpeg"); ffprobe=shutil.which("ffprobe")
        return {"available":bool(ffmpeg),"ffmpeg":ffmpeg,"ffprobe":ffprobe,
                "inspect_mode":"ffprobe" if ffprobe else ("ffmpeg-banner" if ffmpeg else "none")}
    def validate(self, task):
        errors=[]
        for key in ("inputs","output"):
            if not task.get(key): errors.append(f"{key} is required")
        if task.get("fps",24)<=0: errors.append("fps must be positive")
        return errors
    def assemble(self, inputs, output, fps=24, audio_input=None):
        if not inputs: raise ValueError("at least one rendered segment is required")
        # Inputs must already share codec, dimensions, pixel format and time base for concat demuxer.
        import tempfile, os
        fd, listing=tempfile.mkstemp(prefix="ve-concat-",suffix=".txt",text=True)
        try:
            with os.fdopen(fd,"w",encoding="utf-8") as f:
                f.write(concat_entries(inputs))
            argv=["ffmpeg","-hide_banner","-y","-f","concat","-safe","0","-i",listing]
            if audio_input: argv += ["-i",audio_input,"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-shortest"]
            else: argv += ["-map","0:v:0","-map","0:a?","-c","copy"]
            argv += ["-movflags","+faststart",output]
            return run_tool(argv)
        finally: os.unlink(listing)
    def inspect(self, artifact):
        if shutil.which("ffprobe"):
            raw=run_tool(["ffprobe","-v","error","-show_streams","-show_format","-of","json",artifact])
            info=json.loads(raw["stdout"]); info["source"]="ffprobe"; return info
        ffmpeg=shutil.which("ffmpeg")
        if not ffmpeg: raise ToolUnavailable("ffprobe/ffmpeg")
        # ffmpeg exits non-zero ("At least one output file") but prints the banner first.
        completed=subprocess.run([ffmpeg,"-hide_banner","-i",artifact],capture_output=True,text=True,timeout=120,check=False)
        if not os.path.exists(artifact): raise FileNotFoundError(artifact)
        info=_parse_banner(completed.stderr or "")
        info["source"]="ffmpeg-banner"
        return info
    def execute(self, task, workspace): return self.assemble(task["inputs"],task["output"],task.get("fps",24),task.get("audio_input"))


_DURATION = re.compile(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)")
_VIDEO = re.compile(r"Stream #\S+.*?: Video: (\w+)")
_AUDIO = re.compile(r"Stream #\S+.*?: Audio: (\w+)")
_SIZE = re.compile(r"(\d{2,5})x(\d{2,5})")
_FPS = re.compile(r"(\d+(?:\.\d+)?) fps")
_HZ = re.compile(r"(\d+) Hz")
_CHANNELS = re.compile(r"\b(mono|stereo|5\.1|7\.1)\b")


def _parse_banner(text):
    """Extract the ffprobe-shaped subset that matters for delivery QC."""
    streams = []
    duration = None
    match = _DURATION.search(text)
    if match:
        hours, minutes, seconds = match.groups()
        duration = f"{int(hours) * 3600 + int(minutes) * 60 + float(seconds):.3f}"
    for line in text.splitlines():
        line = line.strip()
        if _VIDEO.search(line):
            size = _SIZE.search(line)
            fps = _FPS.search(line)
            streams.append({
                "codec_type": "video",
                "codec_name": _VIDEO.search(line).group(1),
                "width": int(size.group(1)) if size else None,
                "height": int(size.group(2)) if size else None,
                "avg_frame_rate": fps.group(1) + "/1" if fps else "0/0",
            })
        elif _AUDIO.search(line):
            hz = _HZ.search(line)
            channels = _CHANNELS.search(line)
            streams.append({
                "codec_type": "audio",
                "codec_name": _AUDIO.search(line).group(1),
                "sample_rate": hz.group(1) if hz else None,
                "channels": {"mono": 1, "stereo": 2, "5.1": 6, "7.1": 8}.get(channels.group(1)) if channels else None,
            })
    return {"streams": streams, "format": {"duration": duration}, "parser": "ffmpeg-banner"}

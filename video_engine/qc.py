"""Machine-checkable media gates. These checks complement, never replace, viewing/listening."""
from .adapters.ffmpeg import FFmpegAdapter

class QCFailure(RuntimeError): pass

def _parse_rate(value):
    """Parse ffprobe rational frame rates; 'N/A' and '0/0' mean unknown, not zero."""
    try:
        numerator, _, denominator = str(value).partition("/")
        if not denominator or float(denominator) == 0:
            return None
        return float(numerator) / float(denominator)
    except (TypeError, ValueError):
        return None

def inspect_delivery(path: str, expected_width: int|None=None, expected_height: int|None=None, expected_fps: float|None=None) -> dict:
    info=FFmpegAdapter().inspect(path); streams=info.get("streams",[])
    video=next((s for s in streams if s.get("codec_type")=="video"),None)
    audio=next((s for s in streams if s.get("codec_type")=="audio"),None)
    findings=[]
    if not video: findings.append("missing video stream")
    else:
        if expected_width and video.get("width")!=expected_width: findings.append("unexpected width")
        if expected_height and video.get("height")!=expected_height: findings.append("unexpected height")
        if expected_fps:
            actual=_parse_rate(video.get("avg_frame_rate")) or _parse_rate(video.get("r_frame_rate"))
            if actual is None:
                findings.append(f"could not read frame rate for {expected_fps} fps expectation")
            elif abs(actual-expected_fps)>0.02:
                findings.append(f"unexpected fps: {actual}")
    if not audio: findings.append("missing audio stream (if audio is required)")
    if info.get("format", {}).get("duration") in (None, "N/A"):
        findings.append("container duration is unreadable")
    return {"artifact":path,"duration":info.get("format",{}).get("duration"),"video":video,"audio":audio,"findings":findings,"status":"fail" if findings else "pass","review_limit":"metadata only; encoded motion and audio still require human/agent playback review"}

"""Safe subprocess helper: argv only, no shell interpolation."""
import subprocess
from typing import Sequence

class ToolUnavailable(RuntimeError): pass
class ToolFailed(RuntimeError): pass

def run_tool(argv: Sequence[str], timeout: int=3600) -> dict:
    if not argv or not all(isinstance(x,str) for x in argv): raise ValueError("argv must be a non-empty string sequence")
    try:
        p=subprocess.run(list(argv),capture_output=True,text=True,timeout=timeout,check=False)
    except FileNotFoundError as e: raise ToolUnavailable(argv[0]) from e
    except subprocess.TimeoutExpired as e: raise ToolFailed(f"timeout after {timeout}s: {argv[0]}") from e
    result={"argv":list(argv),"returncode":p.returncode,"stdout":p.stdout,"stderr":p.stderr}
    if p.returncode: raise ToolFailed(str(result))
    return result

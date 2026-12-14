"""Render an authored .blend scene in headless Blender; scene authoring is a separate capability."""
import shutil
from .command import run_tool

class BlenderAdapter:
    name="blender"
    def probe(self): return {"available":bool(shutil.which("blender")),"executable":shutil.which("blender"),"mode":"render-existing-blend-scene"}
    def validate(self,task):
        errors=[]
        if not task.get("blend_file"): errors.append("blend_file is required")
        if not task.get("output"): errors.append("output is required")
        if task.get("frame_end",1)<task.get("frame_start",1): errors.append("frame_end precedes frame_start")
        return errors
    def execute(self,task,workspace):
        errors=self.validate(task)
        if errors: raise ValueError("; ".join(errors))
        argv=["blender","--background",task["blend_file"],"--render-output",task["output"],"--frame-start",str(task.get("frame_start",1)),"--frame-end",str(task.get("frame_end",1)),"--render-anim"]
        return run_tool(argv,timeout=int(task.get("timeout_seconds",7200)))
    def inspect(self,artifact): return {"artifact":artifact,"exists":__import__("os").path.exists(artifact)}
    def validate_task(self,task): return self.validate(task)

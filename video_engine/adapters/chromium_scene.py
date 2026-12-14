"""Adapter to the repository's existing Three.js/Chromium scene renderer.

The underlying build_scene.py CLI is positional:
    build_scene.py CONFIG [OUTPUT_NAME] [POSTER_TIME]
Do not pass argparse-style flags; the script does not define them.
"""
from pathlib import Path
from .command import run_tool


class ChromiumSceneAdapter:
    name = "chromium_scene"

    def __init__(self, project_root):
        self.project = Path(project_root).resolve()

    def probe(self):
        """Report availability from the *real* dependency chain.

        A present build_scene.py proves nothing: the script imports playwright,
        numpy and PIL, launches a Chromium binary and muxes with ffmpeg. Probing
        only for the script (the previous behaviour) reported this renderer as
        available on machines where it could not render a single frame.
        """
        from ..capabilities import probe_environment

        target = probe_environment(self.project)["targets"]["chromium_scene"]
        return {
            "available": bool(target["ok"]),
            "renderer": "repository build_scene.py + Playwright Chromium",
            "entrypoint": target["checks"].get("entrypoint"),
            "cli": "CONFIG [OUTPUT_NAME] [POSTER_TIME]",
            "checks": target["checks"],
            "reason": target["reason"],
        }

    def validate(self, task):
        errors = []
        scene_config = task.get("scene_config")
        if not scene_config:
            return ["scene_config is required"]
        config = (self.project / scene_config).resolve()
        try:
            config.relative_to(self.project)
        except ValueError:
            errors.append("scene_config must stay inside youtube_documentary project")
        if not config.is_file():
            errors.append(f"scene config not found: {config}")
        output_name = task.get("output_name")
        if output_name and (Path(output_name).is_absolute() or ".." in Path(output_name).parts):
            errors.append("output_name must be a relative filename/path without '..'")
        if task.get("poster_time") is not None and float(task["poster_time"]) < 0:
            errors.append("poster_time must be non-negative")
        return errors

    def execute(self, task, workspace):
        errors = self.validate(task)
        if errors:
            raise ValueError("; ".join(errors))
        config = (self.project / task["scene_config"]).resolve()
        argv = ["python3", str(self.project / "tools" / "build_scene.py"), str(config)]
        if task.get("output_name") is not None:
            argv.append(str(task["output_name"]))
        if task.get("poster_time") is not None:
            if task.get("output_name") is None:
                argv.append("")
            argv.append(str(task["poster_time"]))
        return run_tool(argv, timeout=int(task.get("timeout_seconds", 7200)))

    def inspect(self, artifact):
        path = Path(artifact)
        return {"artifact": str(path), "exists": path.is_file()}

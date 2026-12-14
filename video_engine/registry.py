"""Capability registry: adapters are only 'available' when a probe proves it.

Statuses follow the engine ladder
(``unavailable < discovered < runnable < tested < quality_verified``).
A probe can promote a capability to ``runnable`` and can demote it when its
dependencies disappear, but it can never revoke an artifact-backed
``quality_verified`` record: that record describes delivered output, so the
probe outcome is stored separately as ``probe_ok`` and callers can check both.

Backwards compatibility: :meth:`CapabilityRegistry.mark_quality_verified`
still accepts the original ``mark_quality_verified(name, evidence_dict)`` form,
and :meth:`require` still returns the adapter object.
"""
from __future__ import annotations

from typing import Any

from .capabilities import RANK, utcnow

_RANK = {**RANK, "unavailable": 0, "probe_failed": 0}
_VERIFICATION_KEYS = {"artifact", "reviewed_by", "reviewed_at", "findings"}


class RegistryError(RuntimeError):
    pass


class CapabilityRegistry:
    def __init__(self) -> None:
        self.adapters: dict[str, Any] = {}
        self.records: dict[str, dict[str, Any]] = {}

    def register(self, adapter: Any) -> None:
        name = getattr(adapter, "name", None)
        if not name:
            raise RegistryError("adapter must expose a name")
        if name in self.adapters:
            raise ValueError(f"duplicate adapter {name}")
        self.adapters[name] = adapter

    def probe_all(self) -> dict[str, dict[str, Any]]:
        for name, adapter in self.adapters.items():
            previous = self.records.get(name, {})
            try:
                probe = adapter.probe()
                ok = bool(probe.get("available"))
                status = "runnable" if ok else "unavailable"
            except Exception as error:  # a broken adapter must not abort the sweep
                probe = {"available": False, "error": f"{type(error).__name__}: {error}"}
                ok = False
                status = "probe_failed"
            if previous.get("status") == "quality_verified":
                # A verified *artifact* is a historical fact; the probe cannot revoke it.
                status = "quality_verified"
            self.records[name] = {
                **{key: value for key, value in previous.items() if key not in ("probe", "probe_ok")},
                "status": status,
                "probe": probe,
                "probe_ok": ok,
                "probed_at": utcnow(),
            }
        return self.records

    def mark_quality_verified(self, name: str, evidence: dict[str, Any] | None = None, **kwargs: Any) -> dict[str, Any]:
        evidence = {**(evidence or {}), **kwargs}
        record = self.records.get(name)
        if record is None:
            # Adapter known but never probed: probe once so the gate is real.
            if name not in self.adapters:
                raise ValueError(f"capability {name!r} is not registered")
            self.probe_all()
            record = self.records[name]
        if record.get("status") not in ("runnable", "tested", "quality_verified"):
            raise ValueError("capability must pass runtime probe first")
        missing = sorted(_VERIFICATION_KEYS - set(evidence))
        if missing:
            raise ValueError(f"verification evidence missing {missing}")
        record.update({
            "status": "quality_verified",
            "quality_evidence": {key: evidence[key] for key in _VERIFICATION_KEYS},
        })
        return record

    def require(self, name: str, minimum: str = "runnable") -> Any:
        record = self.records.get(name)
        if record is None or _RANK.get(record["status"], 0) < _RANK[minimum]:
            raise RegistryError(f"capability {name!r} has not met {minimum} gate")
        if minimum in ("runnable", "tested") and record.get("probe_ok") is False:
            reason = record.get("probe", {}).get("reason") or record.get("probe", {}).get("error") or "probe failed"
            raise RegistryError(f"{name}: last probe failed ({reason})")
        return self.adapters[name]

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": 1,
            "generated_at": utcnow(),
            "capabilities": {name: dict(record) for name, record in self.records.items()},
        }


def default_registry(project_root: str | None = None) -> CapabilityRegistry:
    from .adapters.blender import BlenderAdapter
    from .adapters.ffmpeg import FFmpegAdapter

    registry = CapabilityRegistry()
    registry.register(FFmpegAdapter())
    registry.register(BlenderAdapter())
    if project_root:
        from .adapters.chromium_scene import ChromiumSceneAdapter

        registry.register(ChromiumSceneAdapter(project_root))
    return registry

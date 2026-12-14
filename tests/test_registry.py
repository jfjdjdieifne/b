import unittest

from video_engine.adapters.base import Adapter
from video_engine.registry import CapabilityRegistry, RegistryError


class FakeAdapter:
    def __init__(self, name, available=True, boom=False):
        self.name = name
        self._available = available
        self._boom = boom

    def probe(self):
        if self._boom:
            raise RuntimeError("driver missing")
        return {"available": self._available, "reason": "" if self._available else "not installed"}


class RegistryTests(unittest.TestCase):
    def test_duplicate_registration_rejected(self):
        registry = CapabilityRegistry()
        registry.register(FakeAdapter("ffmpeg"))
        with self.assertRaises(ValueError):
            registry.register(FakeAdapter("ffmpeg"))

    def test_broken_adapter_does_not_abort_the_sweep(self):
        registry = CapabilityRegistry()
        registry.register(FakeAdapter("bad", boom=True))
        registry.register(FakeAdapter("good"))
        records = registry.probe_all()
        self.assertEqual(records["bad"]["status"], "probe_failed")
        self.assertTrue(records["good"]["probe_ok"])

    def test_failed_probe_blocks_require(self):
        registry = CapabilityRegistry()
        registry.register(FakeAdapter("blender", available=False))
        registry.probe_all()
        with self.assertRaises(RegistryError):
            registry.require("blender")

    def test_reprobe_does_not_erase_a_verified_artifact(self):
        registry = CapabilityRegistry()
        adapter = FakeAdapter("ffmpeg")
        registry.register(adapter)
        registry.probe_all()
        registry.mark_quality_verified(
            "ffmpeg", {"artifact": "a.mp4", "reviewed_by": "r", "reviewed_at": "t", "findings": "ok"}
        )
        adapter._available = False
        registry.probe_all()
        record = registry.records["ffmpeg"]
        self.assertEqual(record["status"], "quality_verified")
        self.assertFalse(record["probe_ok"])
        # the artifact record survives, but a runnable gate now fails loudly
        with self.assertRaises(RegistryError):
            registry.require("ffmpeg", "runnable")

    def test_quality_verification_requires_full_evidence(self):
        registry = CapabilityRegistry()
        registry.register(FakeAdapter("ffmpeg"))
        registry.probe_all()
        with self.assertRaises(ValueError):
            registry.mark_quality_verified("ffmpeg", {"artifact": "a.mp4"})

    def test_require_returns_the_adapter(self):
        registry = CapabilityRegistry()
        adapter = FakeAdapter("ffmpeg")
        registry.register(adapter)
        registry.probe_all()
        self.assertIs(registry.require("ffmpeg"), adapter)


if __name__ == "__main__":
    unittest.main()

import unittest

from video_engine.capabilities import Capability, CapabilityBook
from video_engine.models import ProductionJob
from video_engine.planning import assess, explain, requirements_for_job


def job(shots):
    return ProductionJob.from_dict({"job_id": "j", "title": "t", "shots": shots})


def shot(shot_id, medium, actions=None, audio=None):
    return {
        "id": shot_id,
        "beat_id": "b",
        "purpose": "p",
        "medium": medium,
        "scene_id": "s",
        "actions": actions or [],
        "audio_cues": audio or [],
    }


def book_with(*available):
    book = CapabilityBook(".")
    for name in (
        "media_encode",
        "media_inspect",
        "three_d_render",
        "scene_render_2d",
        "archive_acquisition",
        "character_animation",
        "mechanical_simulation",
        "speech_generation",
        "sound_design",
        "music_generation",
        "lip_sync",
    ):
        book.define(Capability(name=name, status="runnable", evidence={"probe": {"ok": True}}))
    for name in book.capabilities:
        if name not in available:
            book.set_status(name, "unavailable", evidence={}, source="probe", note="test fixture")
    return book


class RequirementTests(unittest.TestCase):
    def test_medium_action_and_audio_map_to_capabilities(self):
        requirements = requirements_for_job(
            job(
                [
                    shot(
                        "s1",
                        "three_d",
                        actions=[{"subject": "adam", "verb": "turn"}, {"subject": "lock", "verb": "open", "mechanism": "brass"}],
                        audio=[{"kind": "narration"}, {"kind": "sfx", "sfx": "impact"}],
                    )
                ]
            )
        )
        self.assertIn("three_d_render", requirements)
        self.assertIn("character_animation", requirements)
        self.assertIn("mechanical_simulation", requirements)
        self.assertIn("speech_generation", requirements)
        self.assertIn("sound_design", requirements)
        self.assertEqual(requirements["three_d_render"]["shots"], ["s1"])

    def test_unknown_medium_is_a_blocker_not_a_silent_pass(self):
        requirements = requirements_for_job(job([shot("s1", "hologram")]))
        self.assertIn("unmapped_medium:hologram", requirements)

    def test_unknown_action_verb_is_surfaced(self):
        requirements = requirements_for_job(job([shot("s1", "three_d", actions=[{"subject": "a", "verb": "levitate"}])]))
        self.assertIn("unmapped_action:levitate", requirements)


class AssessmentTests(unittest.TestCase):
    def test_plan_is_blocked_when_character_animation_is_missing(self):
        book = book_with("media_encode", "media_inspect", "three_d_render")
        result = assess(job([shot("s1", "three_d", actions=[{"subject": "adam", "verb": "walk"}])]), book)
        self.assertEqual(result["status"], "blocked")
        names = [blocker["capability"] for blocker in result["blockers"]]
        self.assertIn("character_animation", names)
        blocker = next(b for b in result["blockers"] if b["capability"] == "character_animation")
        self.assertEqual(blocker["shots"], ["s1"])
        self.assertIn("walk", " ".join(blocker["reasons"]))
        self.assertIn("does not mean", result["review_limit"].lower() + " does not mean")

    def test_empty_plan_still_requires_the_delivery_pipeline(self):
        result = assess(job([shot("s1", "three_d")]), book_with("media_encode"))
        names = [blocker["capability"] for blocker in result["blockers"]]
        self.assertIn("media_inspect", names)

    def test_unmapped_medium_blocks(self):
        result = assess(job([shot("s1", "hologram")]), book_with("media_encode", "media_inspect"))
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["blockers"][0]["status"], "unmapped")

    def test_ready_when_every_requirement_is_runnable(self):
        book = book_with("media_encode", "media_inspect", "three_d_render", "speech_generation")
        result = assess(job([shot("s1", "three_d", audio=[{"kind": "narration"}])]), book)
        self.assertEqual(result["status"], "ready", result["blockers"])
        self.assertIn("ready", explain(result).lower())

    def test_minimum_testing_raises_the_bar(self):
        book = book_with("media_encode", "media_inspect", "three_d_render")
        result = assess(job([shot("s1", "three_d")]), book, minimum="tested")
        self.assertEqual(result["status"], "blocked")
        self.assertEqual({b["capability"] for b in result["blockers"]}, {"media_encode", "media_inspect", "three_d_render"})


if __name__ == "__main__":
    unittest.main()

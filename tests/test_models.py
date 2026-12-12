import unittest

from video_engine.models import ProductionJob


PLAN = {
    "job_id": "j",
    "title": "t",
    "shots": [
        {
            "id": "s1",
            "beat_id": "b",
            "purpose": "p",
            "medium": "three_d",
            "scene_id": "sc",
            "mood": "tense",
            "camera_start": {"lens": "wide"},
            "actions": [{"subject": "adam", "verb": "turn", "intent": "surprise"}],
        }
    ],
}


class ForwardCompatibilityTests(unittest.TestCase):
    def test_unknown_director_fields_are_collected_not_fatal(self):
        job = ProductionJob.from_dict(PLAN)
        self.assertEqual(job.shots[0].medium, "three_d")
        self.assertEqual(job.shots[0].actions[0].verb, "turn")
        unrecognised = job.metadata["unrecognised_fields"]
        self.assertEqual(unrecognised["s1"], ["mood"])
        self.assertEqual(unrecognised["s1.camera_start"], ["lens"])
        self.assertEqual(unrecognised["s1.action"], ["intent"])

    def test_strict_mode_refuses_unknown_fields(self):
        with self.assertRaises(ValueError) as ctx:
            ProductionJob.from_dict(PLAN, strict=True)
        message = str(ctx.exception)
        self.assertIn("mood", message)
        self.assertIn("lens", message)

    def test_known_plan_has_no_unrecognised_metadata(self):
        plan = {**PLAN, "shots": [{k: v for k, v in PLAN["shots"][0].items() if k not in ("mood",)}]}
        plan["shots"][0].pop("camera_start")
        plan["shots"][0]["actions"] = [{"subject": "adam", "verb": "turn"}]
        job = ProductionJob.from_dict(plan)
        self.assertNotIn("unrecognised_fields", job.metadata)


if __name__ == "__main__":
    unittest.main()

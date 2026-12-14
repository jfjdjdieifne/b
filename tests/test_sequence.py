"""Adversarial tests for the anti-repetition sequence layer."""
from __future__ import annotations

import unittest
from pathlib import Path

from video_engine.sequence import Card, Rules, Shot, audit, load_bank, plan
from video_engine.sequence.grammar import MOVES, plan_robust

BANK_PATH = Path("Video Engine/02-references/reference-lab/data/technique_db_94cards.json")


def _shots(count: int, *, move="push", kind="insert", transition="cut", card="c1",
           lens="normal", backend="three_d", duration=2.0) -> list[Shot]:
    return [
        Shot(index=i, start=i * duration, duration=duration, kind=kind, move=move, lens=lens,
             transition=transition, card=card, sources=("ww2p1",), backend=backend)
        for i in range(count)
    ]


class AuditTests(unittest.TestCase):
    def test_identical_moves_are_flagged(self) -> None:
        report = audit(_shots(6), Rules())
        codes = {violation["code"] for violation in report["violations"]}
        self.assertIn("REPEAT_MOVE", codes)
        self.assertIn("REPEAT_KIND", codes)
        self.assertIn("REPEAT_TRANSITION", codes)
        self.assertFalse(report["ok"])

    def test_one_repeating_card_is_dominance(self) -> None:
        shots = []
        for i in range(24):
            shots.append(Shot(index=i, start=i * 2.0, duration=2.0,
                              kind=("wide", "insert", "macro", "detail")[i % 4],
                              move=MOVES[i % len(MOVES)], lens=("wide", "normal", "tele", "macro")[i % 4],
                              transition=("cut", "j_cut", "dip", "match_cut")[i % 4],
                              card="loop_card", sources=("ww2p1",),
                              backend=("three_d", "graphics_2d", "footage")[i % 3]))
        report = audit(shots, Rules())
        codes = {violation["code"] for violation in report["violations"]}
        self.assertIn("CARD_DOMINANCE", codes)

    def test_monotone_rhythm_is_flagged(self) -> None:
        shots = _shots(6)
        for index, shot in enumerate(shots):
            shots[index] = Shot(**{**shot.__dict__, "move": MOVES[index % len(MOVES)],
                                   "kind": ("wide", "insert", "macro", "detail", "reveal", "reaction")[index],
                                   "lens": ("wide", "normal", "tele")[index % 3],
                                   "transition": ("cut", "j_cut", "dip", "match_cut")[index % 4],
                                   "backend": ("three_d", "graphics_2d", "footage")[index % 3]})
        report = audit(shots, Rules())
        codes = {violation["code"] for violation in report["violations"]}
        self.assertIn("MONOTONE_RHYTHM", codes)
        self.assertIn("NO_SHORT_SHOT", codes)

    def test_clean_sequence_passes(self) -> None:
        shots = []
        for i in range(36):
            shots.append(Shot(index=i, start=i * 1.6,
                              kind=("wide", "insert", "macro", "detail", "reveal", "reaction")[i % 6],
                              move=MOVES[(i * 3) % len(MOVES)],
                              lens=("wide", "normal", "tele", "macro")[i % 4],
                              transition=("cut", "j_cut", "dip", "match_cut", "whip_pan")[i % 5],
                              card=f"c{i % 12}", sources=(f"s{i % 3}",),
                              backend=("three_d", "graphics_2d", "footage")[i % 3],
                              duration=1.0 + (i % 5) * 0.4))
        report = audit(shots, Rules())
        self.assertTrue(report["ok"], report["violations"][:3])


@unittest.skipUnless(BANK_PATH.is_file(), "technique bank not present in this checkout")
class PlannerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bank = load_bank(BANK_PATH)

    def test_bank_loads_with_sources(self) -> None:
        self.assertGreater(len(self.bank), 20)
        self.assertTrue(all(card.sources for card in self.bank))

    def test_three_minutes_have_no_repetition_violations(self) -> None:
        result = plan_robust(180.0, self.bank, seed=3)
        self.assertTrue(result["audit"]["ok"], result["audit"]["violations"][:3])
        self.assertEqual(result["audit"]["stats"]["shots"], len(result["shots"]))

    def test_every_minute_varies(self) -> None:
        result = plan_robust(600.0, self.bank, seed=1)
        shots = [Shot(index=s["index"], start=s["start"], duration=s["duration"], kind=s["kind"],
                      move=s["move"], lens=s["lens"], transition=s["transition"], card=s["card"],
                      sources=tuple(s["sources"]), backend=s["backend"])
                 for s in result["shots"]]
        for minute in range(10):
            window = [shot for shot in shots if minute * 60 <= shot.start < (minute + 1) * 60]
            if len(window) < 6:
                continue
            self.assertGreaterEqual(len({shot.kind for shot in window}), 5, f"minute {minute} kinds")
            self.assertGreaterEqual(len({shot.move for shot in window}), 5, f"minute {minute} moves")
            self.assertGreaterEqual(len({shot.card for shot in window}), 8, f"minute {minute} cards")

    def test_planner_refuses_without_a_bank(self) -> None:
        with self.assertRaises(ValueError):
            plan(60.0, [])

    def test_deterministic_for_a_seed(self) -> None:
        first = plan(90.0, self.bank, seed=42)
        second = plan(90.0, self.bank, seed=42)
        self.assertEqual(first["shots"], second["shots"])

    def test_different_seeds_produce_different_films(self) -> None:
        first = plan(90.0, self.bank, seed=1)
        second = plan(90.0, self.bank, seed=2)
        self.assertNotEqual([s["card"] for s in first["shots"]], [s["card"] for s in second["shots"]])

    def test_measured_profiles_are_respected(self) -> None:
        from video_engine.sequence.grammar import PROFILES
        for profile in ("magnates", "oversimplified", "oversimplified_slow"):
            result = plan_robust(120.0, self.bank, seed=4, profile=profile)
            audit_info = result["audit"]
            target = PROFILES[profile]["soft_share"]
            self.assertLessEqual(abs(audit_info["stats"]["soft_share"] - target), 0.20, profile)
            self.assertTrue(audit_info["ok"], (profile, audit_info["violations"][:2]))

    def test_masking_follows_the_transition_atlas(self) -> None:
        result = plan_robust(180.0, self.bank, seed=6)
        masking = result["audit"]["stats"]["masking"]
        self.assertGreater(masking["in_motion"], masking["out_of_motion"])

    def test_short_film_still_gets_a_hook(self) -> None:
        result = plan_robust(30.0, self.bank, seed=5)
        self.assertTrue(result["audit"]["ok"], result["audit"]["violations"])
        self.assertLess(result["shots"][0]["duration"], 1.4)

    def test_unknown_cards_are_flagged_as_missing_engine(self) -> None:
        result = plan_robust(120.0, self.bank, seed=2)
        flagged = [s for s in result["shots"] if s["needs_engine"]]
        self.assertTrue(flagged, "concept cards must be reported, not silently shipped")
        self.assertTrue(all(isinstance(s["needs_engine"], bool) for s in result["shots"]))


if __name__ == "__main__":
    unittest.main()

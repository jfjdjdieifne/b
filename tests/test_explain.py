import json
import unittest

from video_engine.capabilities import Capability, CapabilityBook
from video_engine.explain import (
    CausalEdge,
    Claim,
    Concept,
    Dossier,
    REPRESENTATIONS,
    Source,
    choose_representation,
    compile_explanation,
    explain_plan,
    topological_order,
    validate_dossier,
)


def source(source_id="s1", kind="reference", rights="cleared", url=None):
    return Source(
        id=source_id,
        title="t",
        publisher="p",
        url=url or f"https://archive.example.net/{source_id}",
        accessed_at="2026-12-11",
        kind=kind,
        rights=rights,
    )


def claim(claim_id="c1", status="established", **kwargs):
    return Claim(id=claim_id, text="a claim", status=status, source_ids=["s1"], **kwargs)


def concept(concept_id="k1", kind="process", **kwargs):
    kwargs.setdefault("claim_ids", ["c1"])
    kwargs.setdefault("takeaway", "a takeaway")
    kwargs.setdefault("difficulty", 2)
    return Concept(id=concept_id, name=concept_id, summary="s", kind=kind, **kwargs)


def dossier(**overrides):
    base = dict(
        subject="test subject",
        concepts=[concept()],
        claims=[claim()],
        sources=[source()],
        edges=[],
        target_seconds=60.0,
    )
    base.update(overrides)
    return Dossier(**base)


class DossierValidationTests(unittest.TestCase):
    def test_valid_dossier_passes(self):
        report = validate_dossier(dossier())
        self.assertTrue(report.ok, report.errors)

    def test_claim_without_source_is_an_error(self):
        report = validate_dossier(dossier(claims=[Claim(id="c1", text="x")]))
        self.assertTrue(any("no sources" in error for error in report.errors))

    def test_disputed_claim_needs_framing(self):
        report = validate_dossier(dossier(claims=[claim(status="disputed")]))
        self.assertTrue(any("framing" in error for error in report.errors))
        # with framing it passes
        ok = validate_dossier(dossier(claims=[claim(status="disputed", framing="Historians disagree.")]))
        self.assertTrue(ok.ok, ok.errors)

    def test_reconstruction_cannot_claim_archival_evidence(self):
        report = validate_dossier(
            dossier(claims=[claim(status="reconstructed", reconstruction_note="from photos", visual_evidence=True)])
        )
        self.assertTrue(any("cannot claim archival" in error for error in report.errors))

    def test_reconstruction_needs_a_note(self):
        report = validate_dossier(dossier(claims=[claim(status="reconstructed")]))
        self.assertTrue(any("reconstruction_note" in error for error in report.errors))

    def test_unknown_prerequisite_and_claim_are_errors(self):
        report = validate_dossier(
            dossier(concepts=[concept(prerequisite_ids=["nope"], claim_ids=["ghost"])])
        )
        self.assertTrue(any("unknown prerequisite" in error for error in report.errors))
        self.assertTrue(any("unknown claim" in error for error in report.errors))

    def test_prerequisite_cycle_is_reported_with_the_cycle(self):
        a = concept("a", prerequisite_ids=["b"])
        b = concept("b", prerequisite_ids=["a"])
        report = validate_dossier(dossier(concepts=[a, b]))
        self.assertTrue(any("cycle" in error for error in report.errors))
        self.assertIn("a -> b -> a", " ".join(report.errors))

    def test_runtime_budget_rejects_an_impossible_plan(self):
        many = [concept(f"k{i}", difficulty=5) for i in range(8)]
        report = validate_dossier(dossier(concepts=many, target_seconds=60.0))
        self.assertTrue(any("concepts need" in error for error in report.errors))

    def test_placeholder_sources_warn(self):
        report = validate_dossier(dossier(sources=[source(url="https://example.org/x")]))
        self.assertTrue(any("placeholder" in warning for warning in report.warnings))

    def test_cause_after_effect_warns(self):
        a = concept("a", kind="causal_chain")
        b = concept("b", kind="chronology", prerequisite_ids=["a"])
        report = validate_dossier(dossier(concepts=[a, b], edges=[CausalEdge("b", "a")]))
        self.assertTrue(any("after its effect" in warning for warning in report.warnings))

    def test_unknown_fields_are_tolerated_but_strict_mode_refuses(self):
        raw = {"subject": "s", "concepts": [{"id": "k", "name": "n", "summary": "s", "colour": "red"}]}
        parsed = Dossier.from_dict(raw)
        self.assertEqual(parsed.metadata["unrecognised_fields"]["concept:k"], ["colour"])
        with self.assertRaises(Exception):
            Dossier.from_dict({"subject": "s", "concepts": [{"id": "k", "name": "n", "summary": "s", "colour": "red"}]},
                              strict=True)


class OrderingTests(unittest.TestCase):
    def test_prerequisites_come_first_and_ties_break_deterministically(self):
        hard = Concept(id="hard", name="h", summary="s", difficulty=5, claim_ids=["c1"])
        easy = Concept(id="easy", name="e", summary="s", difficulty=1, claim_ids=["c1"], prerequisite_ids=["hard"])
        tie_b = Concept(id="b", name="b", summary="s", difficulty=2, claim_ids=["c1"])
        tie_a = Concept(id="a", name="a", summary="s", difficulty=2, claim_ids=["c1"])
        order, cycle = topological_order(dossier(concepts=[easy, hard, tie_b, tie_a]))
        self.assertIsNone(cycle)
        self.assertEqual(order, ["a", "b", "hard", "easy"])
        self.assertLess(order.index("hard"), order.index("easy"))  # prerequisite precedes dependent

    def test_order_is_stable_across_calls(self):
        items = [concept("x"), concept("y"), concept("z")]
        first, _ = topological_order(dossier(concepts=items))
        second, _ = topological_order(dossier(concepts=list(reversed(items))))
        self.assertEqual(first, second)


class RepresentationTests(unittest.TestCase):
    def book(self, *runnable):
        book = CapabilityBook(".")
        for name in ("three_d_render", "scene_render_2d", "archive_acquisition",
                     "character_animation", "generative_image_provider", "speech_generation"):
            book.define(Capability(name=name, status="runnable", evidence={"probe": {"ok": True}}))
        for name in book.capabilities:
            if name not in runnable:
                book.set_status(name, "unavailable", source="probe")
        return book

    def test_process_prefers_3d_cutaway(self):
        choice = choose_representation(concept(kind="process"), dossier(), self.book("three_d_render"))
        self.assertEqual(choice.intended, "three_d_cutaway")
        self.assertEqual(choice.chosen, "three_d_cutaway")
        self.assertTrue(choice.available)
        self.assertFalse(choice.degraded)

    def test_falls_back_when_the_best_representation_is_unavailable(self):
        choice = choose_representation(concept(kind="process"), dossier(), self.book("scene_render_2d"))
        self.assertEqual(choice.intended, "three_d_cutaway")
        self.assertEqual(choice.chosen, "animated_diagram")
        self.assertTrue(choice.degraded)
        self.assertTrue(choice.available)
        self.assertTrue(any("three_d_render" in item["reason"] for item in choice.rejected))

    def test_archive_is_rejected_without_archival_evidence(self):
        """A film must not invent footage for something with no archive source."""
        choice = choose_representation(concept(kind="actor"), dossier(), self.book("scene_render_2d"))
        rejected = {item["representation"] for item in choice.rejected}
        self.assertIn("portrait_photograph", rejected)
        self.assertIn("archive_footage", rejected)
        self.assertTrue(any("fabricate" in item["reason"] for item in choice.rejected))

    def test_archive_is_allowed_with_a_backed_archive_source(self):
        backed = dossier(
            sources=[source("s1", kind="archive")],
            claims=[claim(visual_evidence=True)],
        )
        choice = choose_representation(concept(kind="actor"), backed, self.book("archive_acquisition"))
        self.assertEqual(choice.intended, "portrait_photograph")
        self.assertEqual(choice.chosen, "portrait_photograph")
        self.assertTrue(choice.available)

    def test_blocked_when_nothing_is_runnable(self):
        choice = choose_representation(concept(kind="process"), dossier(), self.book())
        self.assertFalse(choice.available)
        self.assertIn("no viable candidate is runnable", choice.blocked_reason)
        self.assertIn("three_d_render", choice.blocked_reason)

    def test_every_representation_has_a_known_capability(self):
        book = self.book()
        for name, representation in REPRESENTATIONS.items():
            self.assertIn(representation.capability, book.capabilities, name)


class CompilerTests(unittest.TestCase):
    def rich_dossier(self):
        return dossier(
            subject="how a dam works",
            concepts=[
                Concept(id="k1", name="Water pressure", summary="s", kind="process", difficulty=2,
                        claim_ids=["c1"], takeaway="Depth creates pressure."),
                Concept(id="k2", name="Turbine", summary="s", kind="structure", difficulty=3,
                        prerequisite_ids=["k1"], claim_ids=["c1"], takeaway="Pressure spins the blades."),
            ],
            target_seconds=60.0,
        )

    def fully_runnable_book(self):
        book = CapabilityBook(".")
        for name in ("three_d_render", "scene_render_2d", "media_encode", "media_inspect",
                     "speech_generation", "sound_design"):
            book.define(Capability(name=name, status="runnable", evidence={"probe": {"ok": True}}))
        return book

    def test_invalid_dossier_produces_no_beats_and_explains_why(self):
        broken = dossier(claims=[Claim(id="c1", text="unsourced")])
        plan = compile_explanation(broken, self.fully_runnable_book())
        self.assertFalse(plan.valid)
        self.assertEqual(plan.beats, [])
        self.assertTrue(plan.blockers)
        self.assertIn("DOSSIER REJECTED", explain_plan(plan))

    def test_beats_follow_reading_order_and_carry_their_claims(self):
        plan = compile_explanation(self.rich_dossier(), self.fully_runnable_book())
        self.assertTrue(plan.valid, plan.validation)
        self.assertEqual([beat.concept_id for beat in plan.beats], ["k1", "k2"])
        self.assertEqual(plan.beats[0].id, "b01")
        self.assertEqual(plan.beats[0].claims[0]["status"], "established")

    def test_illustrations_require_an_on_screen_label(self):
        plan = compile_explanation(self.rich_dossier(), self.fully_runnable_book())
        self.assertTrue(any("Illustration" in label for label in plan.beats[0].labels_required))

    def test_producible_only_when_every_capability_is_ready(self):
        plan = compile_explanation(self.rich_dossier(), self.fully_runnable_book())
        self.assertTrue(plan.producible, plan.blockers)
        starved = CapabilityBook(".")
        starved.define(Capability(name="three_d_render", status="unavailable"))
        plan = compile_explanation(self.rich_dossier(), starved)
        self.assertFalse(plan.producible)
        names = {blocker["capability"] for blocker in plan.blockers}
        self.assertIn("three_d_render", names)
        # no speech backend: narration degrades to a caption track, so the
        # audio requirement becomes procedural sound design
        self.assertIn("sound_design", names)
        self.assertTrue(any("caption" in note for note in plan.delivery_notes))

    def test_narration_cue_used_when_speech_is_available(self):
        plan = compile_explanation(self.rich_dossier(), self.fully_runnable_book())
        self.assertEqual(plan.delivery_notes, [])
        self.assertTrue(plan.shots)
        self.assertTrue(all(shot["audio_cues"][0]["kind"] == "narration" for shot in plan.shots))

    def test_blockers_name_the_concepts_they_affect(self):
        starved = CapabilityBook(".")
        plan = compile_explanation(self.rich_dossier(), starved)
        blocker = next(b for b in plan.blockers if b["capability"] == "three_d_render")
        self.assertEqual(blocker["shots"], ["k1", "k2"])

    def test_compilation_is_deterministic(self):
        first = compile_explanation(self.rich_dossier(), self.fully_runnable_book()).to_dict()
        second = compile_explanation(self.rich_dossier(), self.fully_runnable_book()).to_dict()
        self.assertEqual(json.dumps(first, sort_keys=True), json.dumps(second, sort_keys=True))

    def test_plan_never_claims_a_render_happened(self):
        plan = compile_explanation(self.rich_dossier(), self.fully_runnable_book())
        text = explain_plan(plan).lower()
        self.assertIn("no frame has been rendered", text)


if __name__ == "__main__":
    unittest.main()

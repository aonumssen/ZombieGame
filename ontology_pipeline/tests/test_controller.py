"""Controller boundaries and real counterexamples, rather than implementation mirrors."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ontology import ROOT, read, check_ontology, validate_graph, infer_types
from pipeline import run, static_checks
from checks import acceptance
from engine import new_world, tick


class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.ontology = read(ROOT / "ontologies/v1.json")
        self.candidate = read(ROOT / "candidates/accepted.json")

    def test_accepted_candidate_meets_trusted_behavior(self):
        self.assertEqual(static_checks(self.candidate, self.ontology), [])
        self.assertTrue(all(test["passed"] for test in acceptance(self.candidate["policy"])))

    def test_inheritance_inference_and_unsatisfiable_class(self):
        self.assertIn("Agent", infer_types(["Civilian"], self.ontology))
        self.assertTrue(check_ontology(read(ROOT / "ontologies/v0_rejected.json")))

    def test_disjoint_instances_are_rejected(self):
        self.assertTrue(validate_graph({"bad": {"types": ["Civilian", "Zombie"]}}, self.ontology))

    def test_missing_reference_and_cardinality(self):
        graph = deepcopy(self.candidate["graph"])
        graph["rescue_example"]["links"]["target"] = ["c01", "missing"]
        errors = validate_graph(graph, self.ontology)
        self.assertTrue(any(e.startswith("G05") for e in errors))
        self.assertTrue(any(e.startswith("G06") for e in errors))

    def test_behavior_catches_structurally_valid_early_win(self):
        candidate = read(ROOT / "candidates/early_victory.json")
        self.assertEqual(static_checks(candidate, self.ontology), [])
        failed = [t["id"] for t in acceptance(candidate["policy"]) if not t["passed"]]
        self.assertIn("T01", failed)

    def test_reject_and_repair(self):
        with tempfile.TemporaryDirectory() as directory:
            report = run([ROOT / "candidates/wrong_target.json", ROOT / "candidates/repaired.json"], directory)
            self.assertTrue(report["released"])
            self.assertFalse(report["attempts"][0]["accepted"])
            self.assertTrue(report["attempts"][1]["accepted"])

    def test_failed_change_preserves_release(self):
        with tempfile.TemporaryDirectory() as directory:
            run([ROOT / "candidates/accepted.json"], directory)
            release = Path(directory) / "release.json"
            before = release.read_bytes()
            report = run([ROOT / "candidates/early_victory.json"], directory)
            self.assertFalse(report["released"])
            self.assertEqual(release.read_bytes(), before)

    def test_retry_budget_stops_before_valid_fourth_attempt(self):
        with tempfile.TemporaryDirectory() as directory:
            report = run([ROOT / "candidates/wrong_target.json"] * 3 + [ROOT / "candidates/accepted.json"], directory)
            self.assertEqual(len(report["attempts"]), 3)
            self.assertFalse(report["released"])
            self.assertFalse((Path(directory) / "release.json").exists())

    def test_unreviewed_ontology_change_is_blocked(self):
        with tempfile.TemporaryDirectory() as directory:
            from pipeline import write_json
            self.ontology["campaign"]["rescue_goal"] = 9
            path = Path(directory) / "changed.json"
            write_json(path, self.ontology)
            report = run([ROOT / "candidates/accepted.json"], directory, ontology_path=path)
            self.assertFalse(report["released"])
            self.assertTrue(report["baseline_errors"])

    def test_schema_rejects_boolean_integer_and_untrusted_fields(self):
        self.candidate["policy"]["levels"][0]["zombies"] = True
        self.candidate["policy"]["exec"] = "arbitrary code"
        self.assertTrue(static_checks(self.candidate, self.ontology))

    def test_serial_threads_rollback_and_checkpoint_suite(self):
        results = acceptance(self.candidate["policy"])
        self.assertTrue(all(t["passed"] for t in results if t["id"] in ("T08", "T09", "T10")))

    def test_prior_tick_conversions_can_infect_next_tick(self):
        world = new_world(self.candidate["policy"])
        world["civilians"][0].update(x=20, y=20, infection=99)
        world["civilians"][1].update(x=21, y=20, infection=0)
        world["zombies"][0].update(x=20, y=20)
        world, _ = tick(world, self.candidate["policy"])
        world["civilians"][1]["infection"] = 99
        world["zombies"] = [z for z in world["zombies"] if z["id"].startswith("converted_")]
        world["killed"] = world["initial_zombies"]
        world, events = tick(world, self.candidate["policy"])
        self.assertTrue(any(e["target"] == "c01" and e["kind"] == "InfectionEvent" for e in events))


if __name__ == "__main__":
    unittest.main()

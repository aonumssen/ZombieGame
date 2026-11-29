"""Reproduce accepted, rejected, repaired, changed and ablated development runs."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import platform
from time import perf_counter
from ontology import ROOT, read, check_ontology, infer_types, validate_graph, digest
from pipeline import run, write_json, static_checks
from checks import acceptance
from engine import new_world, tick


def main(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    ontology = read(ROOT / "ontologies/v1.json")
    write_json(output / "ontology_review.json", {
        "rejected_proposal": check_ontology(read(ROOT / "ontologies/v0_rejected.json")),
        "accepted_proposal": check_ontology(ontology),
        "inferred_civilian_types": sorted(infer_types(["Civilian"], ontology)),
        "competency_questions": ontology["competency_questions"]})
    scenarios = {
        "01_accepted": ["accepted"],
        "02_semantic_repair": ["wrong_target", "repaired"],
        "03_behavior_repair": ["early_victory", "repaired"],
        "04_harder_change": ["harder"],
        "05_retry_exhausted": ["wrong_target", "unknown_class", "missing_participant"]}
    summaries = {}
    for name, candidates in scenarios.items():
        if name == "04_harder_change":
            baseline = run([ROOT / "candidates/accepted.json"], output / name)
            write_json(output / name / "baseline_report.json", baseline)
        report = run([ROOT / f"candidates/{c}.json" for c in candidates], output / name)
        summaries[name] = {"released": report["released"], "attempts": len(report["attempts"]),
                           "release_sha256": report.get("release_sha256")}
    drift = deepcopy(ontology)
    drift["campaign"]["rescue_goal"] = 9
    write_json(output / "drifted_ontology.json", drift)
    report = run([ROOT / "candidates/accepted.json"], output / "06_ontology_drift", ontology_path=output / "drifted_ontology.json")
    summaries["06_ontology_drift"] = {"released": report["released"], "errors": report["baseline_errors"]}
    # Preserve an existing release when a later proposed change fails.
    preservation = output / "07_release_preserved"
    run([ROOT / "candidates/accepted.json"], preservation)
    before = (preservation / "release.json").read_bytes()
    rejected = run([ROOT / "candidates/early_victory.json"], preservation)
    write_json(preservation / "preservation.json", {"new_change_released": rejected["released"],
               "previous_release_unchanged": before == (preservation / "release.json").read_bytes(),
               "previous_release_sha256": hashlib.sha256(before).hexdigest()})
    # Controlled fault injection: every configuration evaluates identical inputs.
    mutants = [p for p in sorted((ROOT / "candidates").glob("*.json")) if p.stem not in ("accepted", "repaired", "harder")]
    ablation = []
    for path in mutants:
        candidate = read(path)
        static = static_checks(candidate, ontology)
        tests = acceptance(candidate["policy"])
        failed = [test["id"] for test in tests if not test["passed"]]
        ablation.append({"fault": path.stem, "static_errors": static, "failed_tests": failed,
                         "escapes_no_gates": True, "escapes_static_only": not static,
                         "escapes_behavior_only": not failed, "escapes_full": not static and not failed})
    write_json(output / "ablation.json", {"design": "paired deterministic fault injection; not naive model error rates",
               "mutant_count": len(ablation), "results": ablation,
               "escaped": {k: sum(row[k] for row in ablation) for k in ("escapes_no_gates", "escapes_static_only", "escapes_behavior_only", "escapes_full")}})
    # Concrete gameplay with actual runtime events, population changes and hashes.
    policy = read(ROOT / "candidates/accepted.json")["policy"]
    world = new_world(policy)
    world["civilians"][0].update(x=0, y=0)
    world["civilians"][1].update(x=20, y=20, infection=99)
    world["zombies"][0].update(x=20, y=20)
    world["zombies"][1].update(x=3, y=0)
    start = deepcopy(world)
    world, events = tick(world, policy, shoot="z001", backend="threads")
    runtime_graph = {"player": {"types": ["Player"]}}
    runtime_graph.update({c["id"]: {"types": ["Civilian"]} for c in start["civilians"]})
    runtime_graph.update({z["id"]: {"types": ["Zombie"]} for z in start["zombies"]})
    for i, event in enumerate(events):
        runtime_graph[f"event_{i}"] = {"types": [event["kind"]], "links": {"source": [event["source"]], "target": [event["target"]]}}
    errors = validate_graph(runtime_graph, ontology)
    assert not errors, errors
    write_json(output / "gameplay.json", {"before": start, "after": world, "events": events,
               "runtime_graph": runtime_graph, "ontology_errors": errors, "state_sha256": digest(world)})
    # Timings are a local controller smoke measurement, not model productivity.
    candidate = read(ROOT / "candidates/accepted.json")
    timings = []
    for _ in range(3):
        t = perf_counter()
        static_checks(candidate, ontology)
        acceptance(candidate["policy"])
        timings.append(round((perf_counter() - t) * 1000, 3))
    summary = {"runs": summaries, "mutants": len(ablation),
               "escaped": {k: sum(row[k] for row in ablation) for k in ("escapes_no_gates", "escapes_static_only", "escapes_behavior_only", "escapes_full")},
               "gameplay": {"rescued": world["rescued"], "converted": world["converted"], "killed": world["killed"], "zombies": len(world["zombies"]), "event_count": len(events)},
               "local_validation_ms": timings, "python": platform.python_version(), "platform": platform.platform(),
               "additional_model_calls": 0}
    write_json(output / "summary.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(ROOT / "evidence/demo"))
    main(parser.parse_args().output)

"""Fail-closed development controller for bounded AI-generated game policies."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile
from ontology import ROOT, read, digest, check_ontology, validate_graph, to_turtle
from checks import acceptance, TEST_IDS

STEPS = ["capture requirements", "resolve competency questions", "propose ontology",
         "validate and verify frozen ontology", "validate requirement traceability",
         "compile grounded prompt", "ingest AI proposal", "check structure and ontology",
         "execute behavioral checks", "return feedback and bound retries",
         "analyze change impact", "publish accepted artifact and evidence"]


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def static_checks(candidate, ontology):
    errors = []
    expected = {"candidate_id", "ontology_version", "policy", "graph", "traceability"}
    if not isinstance(candidate, dict) or set(candidate) != expected:
        return ["C01 candidate envelope requires exactly " + ", ".join(sorted(expected))]
    if candidate["ontology_version"] != ontology["version"]:
        errors.append("C02 ontology version mismatch")
    policy = candidate["policy"]
    fields = {"rescue_goal", "win_level", "rescue_once", "loss_precedence", "levels"}
    if not isinstance(policy, dict) or set(policy) != fields:
        return errors + ["C03 unexpected or missing policy field"]
    for key in ("rescue_goal", "win_level"):
        if type(policy[key]) is not int:
            errors.append(f"C03 {key} must be an integer")
    for key in ("rescue_once", "loss_precedence"):
        if type(policy[key]) is not bool:
            errors.append(f"C03 {key} must be boolean")
    if policy["rescue_goal"] != ontology["campaign"]["rescue_goal"]:
        errors.append("C04 rescue goal drifts from approved ontology")
    rows = policy["levels"]
    if not isinstance(rows, list) or len(rows) != 10:
        errors.append("C05 exactly ten levels required")
    else:
        for index, row in enumerate(rows, 1):
            if not isinstance(row, dict) or set(row) != {"level", "zombies", "spawn_interval"}:
                errors.append(f"C06 invalid level record at {index}")
                continue
            if any(type(row[key]) is not int for key in row):
                errors.append(f"C06 noninteger level record at {index}")
            elif row["level"] != index or not 1 <= row["zombies"] <= 100 or not 2 <= row["spawn_interval"] <= 6:
                errors.append(f"C06 level bounds or numbering at {index}")
    if not isinstance(candidate["graph"], dict):
        errors.append("C07 graph must be an object")
    else:
        try:
            errors.extend(validate_graph(candidate["graph"], ontology))
            represented = {kind for node in candidate["graph"].values() for kind in node.get("types", [])}
            if not set(ontology["events"]) <= represented:
                errors.append("C07 graph must demonstrate every declared event kind")
        except (KeyError, TypeError, AttributeError) as error:
            errors.append(f"C07 malformed graph: {type(error).__name__}")
    expected_trace = read(ROOT / "traceability.json")
    if candidate["traceability"] != expected_trace:
        errors.append("C08 traceability differs from trusted requirement test mapping")
    return errors


def impact(previous, current):
    if previous is None:
        return {"changed_policy_fields": sorted(current), "required_tests": TEST_IDS}
    fields = sorted(key for key in current if current[key] != previous[key])
    # This tiny framework reruns the full suite rather than trusting selective tests.
    return {"changed_policy_fields": fields, "required_tests": TEST_IDS}


def compile_prompt(ontology):
    return ((ROOT / "prompts/03_implementation.txt").read_text()
            + "\nAPPROVED ONTOLOGY\n" + json.dumps(ontology, indent=2)
            + "\nREQUIREMENTS\n" + json.dumps(read(ROOT / "requirements.json"), indent=2)
            + "\nREQUIRED TRACEABILITY\n" + json.dumps(read(ROOT / "traceability.json"), indent=2))


def run(candidate_paths, output, *, ontology_path=None, max_attempts=3):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    ont = read(ontology_path or ROOT / "ontologies/v1.json")
    lock = read(ROOT / "ontologies/approved.lock.json")
    report = {"steps": STEPS, "attempts": [], "released": False,
              "started_utc": datetime.now(timezone.utc).isoformat(),
              "ontology_sha256": digest(ont), "requirements_sha256": digest(read(ROOT / "requirements.json"))}
    errors = check_ontology(ont)
    if digest(ont) != lock["ontology_sha256"]:
        errors.append("L01 ontology hash differs from reviewed baseline")
    if digest(read(ROOT / "requirements.json")) != lock["requirements_sha256"]:
        errors.append("L02 requirements hash differs from reviewed baseline")
    if digest(read(ROOT / "traceability.json")) != lock["traceability_sha256"]:
        errors.append("L03 traceability hash differs from reviewed baseline")
    if errors:
        report["baseline_errors"] = errors
        write_json(output / "report.json", report)
        return report
    (output / "grounded_prompt.txt").write_text(compile_prompt(ont))
    (output / "ontology.ttl").write_text(to_turtle(ont))
    prior_release = output / "release.json"
    previous = read(prior_release)["candidate"]["policy"] if prior_release.exists() else None
    for number, path in enumerate(candidate_paths[:max_attempts], 1):
        attempt = {"number": number, "candidate_file": Path(path).name}
        attempt_dir = output / f"attempt_{number:02}"
        try:
            candidate = read(path)
            attempt["candidate_sha256"] = digest(candidate)
            write_json(attempt_dir / "candidate.json", candidate)
            attempt["static_errors"] = static_checks(candidate, ont)
        except (ValueError, TypeError, KeyError) as error:
            attempt["static_errors"] = [f"C00 invalid input: {error}"]
        if not attempt["static_errors"]:
            attempt["tests"] = acceptance(candidate["policy"])
            attempt["impact"] = impact(previous, candidate["policy"])
            previous = candidate["policy"]
        passed = not attempt["static_errors"] and all(test["passed"] for test in attempt.get("tests", []))
        attempt["accepted"] = passed
        report["attempts"].append(attempt)
        write_json(attempt_dir / "feedback.json", attempt)
        if passed:
            payload = {"candidate": candidate, "candidate_sha256": digest(candidate),
                       "ontology_sha256": digest(ont), "requirements_sha256": report["requirements_sha256"]}
            # Replace only after all gates pass; an earlier release survives failures.
            with tempfile.NamedTemporaryFile("w", dir=output, delete=False) as handle:
                json.dump(payload, handle, indent=2, sort_keys=True)
                handle.write("\n")
                temp_path = handle.name
            os.replace(temp_path, output / "release.json")
            report["released"] = True
            report["release_sha256"] = digest(payload)
            break
    report["retry_budget"] = max_attempts
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    write_json(output / "report.json", report)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidates", nargs="+")
    parser.add_argument("--output", default="evidence/manual")
    parser.add_argument("--ontology")
    parser.add_argument("--max-attempts", type=int, choices=range(1, 4), default=3)
    args = parser.parse_args()
    result = run(args.candidates, args.output, ontology_path=args.ontology, max_attempts=args.max_attempts)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["released"] else 1)

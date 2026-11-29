# Ontology controlled development for the Zombie Game

This folder is a complete, dependency-free assignment submission for Anthony Numssen's Outbreak Last Light framework. It adds a development controller and a small headless simulation alongside the existing game.

Start with [the submission report](docs/SUBMISSION.md), [all major prompts](docs/PROMPTS.md), and [the demonstration script](docs/DEMO_GUIDE.md).

From the repository root, with Python 3.10 or newer:

```bash
python3 ontology_pipeline/demo.py
python3 -m unittest discover -s ontology_pipeline/tests -v
```

A single controlled development run:

```bash
python3 ontology_pipeline/pipeline.py ontology_pipeline/candidates/wrong_target.json ontology_pipeline/candidates/repaired.json --output ontology_pipeline/evidence/my_repair
```

The first candidate is rejected; the corrected candidate passes thirteen behavior checks and produces `release.json`. A failed run exits with status 1 and preserves any previous release.

No API key, model download, package installation, or extra subscription is required to replay the demos. This active ChatGPT assistant authored the AI artifacts. The CLI validates and replays them; it does not call an LLM. Additional live generations can use any model by pasting a saved grounded prompt and supplying its JSON response to the same controller.

| File or directory | Purpose |
| --- | --- |
| `ontology.py` | Subclass inference, disjointness, participant constraints and OWL Turtle export |
| `ontologies/` | Rejected ontology, frozen ontology, RDF exports and baseline hashes |
| `requirements.json`, `traceability.json` | Numbered requirements and trusted checks |
| `engine.py` | Pure tick simulation with rescue, infection, shooting and reinforcements |
| `checks.py` | Thirteen trusted acceptance checks |
| `pipeline.py` | Version checks, grounded prompts, validation, bounded retries and atomic release |
| `candidates/` | AI authored baseline, repair and feature change, plus nine injected faults |
| `prompts/` | Eight complete role prompt templates |
| `tests/` | Controller boundary and regression tests |
| `evidence/session/` | AI provenance, actual repair context and real development defect |
| `evidence/demo/` | Saved intermediate candidates, gate decisions, tests and concrete outcomes |
| `docs/` | Submission report, prompt collection and live demonstration guide |

The interpreter implements the explicit subset documented in the report. It is not a complete OWL or SHACL engine. The injected-fault results measure these controls on these inputs, rather than an AI model's general error rate.

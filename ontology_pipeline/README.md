# Midterm #2

**Ontology guided development for Outbreak Last Light**

This folder adds a way to check AI suggestions before accepting changes to the Zombie Game. It includes a small simulation, an ontology that defines the game's concepts, and tests that check what actually happens during play.

Start with the [report](docs/SUBMISSION.md), [complete prompts](docs/PROMPTS.md), or [demo walkthrough](docs/DEMO_GUIDE.md).

Use Python 3.10 or newer. From the repository root, run:

```bash
python3 ontology_pipeline/demo.py
python3 -m unittest discover -s ontology_pipeline/tests -v
```

To see an invalid rescue target get rejected and then corrected:

```bash
python3 ontology_pipeline/pipeline.py ontology_pipeline/candidates/wrong_target.json ontology_pipeline/candidates/repaired.json --output ontology_pipeline/evidence/my_repair
```

The first proposal tries to rescue a zombie. The second fixes the target, passes all thirteen behavior checks and produces `release.json`. A failed run returns exit status 1 and leaves any earlier accepted release in place.

The demos replay saved AI responses, so they need no API key, package installation or extra subscription. The ChatGPT assistant in the project conversation helped write the code and examples. To check a new model response, give the model a saved `grounded_prompt.txt`, save its JSON output and submit that file to the controller.

| File or folder | What it contains |
| --- | --- |
| `ontology.py` | Inheritance and relationship checks, plus an OWL Turtle export |
| `ontologies/` | Valid and deliberately invalid ontology examples, exports and saved hashes |
| `requirements.json`, `traceability.json` | Game requirements and the checks linked to each one |
| `engine.py` | The demo game: rescue, infection, shooting, pursuing zombies and reinforcements |
| `checks.py` | Thirteen checks of the game behavior |
| `pipeline.py` | Proposal checks, feedback, a three-attempt limit and acceptance of passing changes |
| `candidates/` | The original policy, a repair, harder levels and nine deliberately faulty proposals |
| `prompts/` | Eight complete prompt templates |
| `tests/` | Controller tests, including a regression for a bug found during development |
| `evidence/session/` | How AI was used, the actual repair context and the development bug |
| `evidence/demo/` | Saved candidates, feedback, test results and gameplay outcomes |
| `docs/` | The report, prompt collection and demo walkthrough |

The ontology interpreter handles the specific rules explained in the report. It is not a complete OWL or SHACL engine. The fault comparison shows which mistakes these checks catch in the supplied examples; it does not estimate a model's general error rate.

# Midterm #2

**Demo walkthrough for the development pipeline**

This takes about six minutes. Use Python 3.10 or newer and open Terminal in the repository root on the `ontology-development-pipeline` branch. You do not need extra packages or a new model response.

Except for the commands, file paths below are relative to `ontology_pipeline/`.

1. Open `ontologies/v0_rejected.json`. Civilian inherits from both Human and Zombie, which contradicts the rule that they cannot describe the same current individual. Compare it with the corrected hierarchy in `ontologies/v1.json`.
2. Run the demos:

   ```bash
   python3 ontology_pipeline/demo.py
   ```

3. Open `evidence/demo/ontology_review.json`. Show why the invalid ontology failed and how Civilian is also recognized as Human, Agent and Thing.
4. Open `evidence/demo/02_semantic_repair/attempt_01/feedback.json`. G07 says the rescue needs a Civilian target. Compare `attempt_02/candidate.json`, where the target is now civilian `c01`.
5. Open `evidence/demo/03_behavior_repair/attempt_01/feedback.json`. This proposal passes the format checks but fails T01 with `level 9: won`. The corrected proposal passes all thirteen behavior checks.
6. Open `evidence/demo/04_harder_change/report.json`. Only `levels` changed. The campaign now reaches 30 starting zombies on Level 10, and all thirteen behavior checks still pass.
7. Open `evidence/demo/gameplay.json`. One civilian is rescued, another becomes a zombie and one zombie is shot. Show the three events and the population counts before and after the tick. The event graph passes the ontology checks.
8. Open `evidence/demo/ablation.json`. Nine faulty proposals get through when there are no checks, four get through with static checks alone, four with behavior checks alone, and none with both. These faults were added deliberately to compare the checks.
9. Open `evidence/demo/07_release_preserved/preservation.json`. The rejected change left the earlier release unchanged. Then show `05_retry_exhausted/report.json` and `06_ontology_drift/report.json` for the three-attempt limit and the changed-specification check.
10. Show `evidence/session/development_defect.json` for the real bug found while building the demo. Use `live_repair_prompt.txt` and `ai_provenance.json` to explain which AI work happened in the conversation and which responses the command-line demos replay.
11. Run the controller tests:

    ```bash
    python3 -m unittest discover -s ontology_pipeline/tests -v
    ```

To try a new AI response, copy a run's `grounded_prompt.txt` into an available model. Save only its JSON response in a new file, then run:

```bash
python3 ontology_pipeline/pipeline.py path/to/new_candidate.json --output ontology_pipeline/evidence/fresh_candidate
```

If it fails, give the model Prompt 05, the candidate and the feedback from `attempt_01/feedback.json`. Check the replacement against the same rules, with a limit of three attempts. If access or rate limits interrupt the work, save the evidence and notify Fanchao immediately. Leaving out demos requires his permission.

The prompt templates were edited for readability after the original runs. Saved session records and demo evidence still show the prompts and responses from those runs.

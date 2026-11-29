# Demonstrating the ontology development pipeline

Allow about six minutes. Use Python 3.10 or newer and open Terminal in the repository root. No packages or new model calls are required.

1. Open `ontologies/v0_rejected.json` and show Civilian inheriting from both Human and Zombie. Open `v1.json` and show the corrected hierarchy, disjointness axioms and event participants.
2. Run the complete replay:

   ```bash
   python3 ontology_pipeline/demo.py
   ```

3. Open `evidence/demo/ontology_review.json`. Show the rejected ontology diagnostic and the inferred superclass list for Civilian.
4. Open `evidence/demo/02_semantic_repair/attempt_01/feedback.json`. Explain G07: the proposed rescue target is a zombie. Compare `attempt_02/candidate.json`, which points to civilian `c01`.
5. Open `evidence/demo/03_behavior_repair/attempt_01/feedback.json`. Show that structural checks pass, but T01 fails with `level 9: won`. The second attempt passes all thirteen checks.
6. Open `evidence/demo/04_harder_change/report.json`. The change affects only `levels`; zombie progression now ends at 30 on Level 10. All thirteen checks still pass.
7. Open `evidence/demo/gameplay.json`. Show the three actual events and the before and after populations: one rescue, one conversion and one kill. The runtime graph has no ontology errors.
8. Open `evidence/demo/ablation.json`. Compare nine faulty proposals across no gates, static checks, behavior checks and the full pipeline: 9, 4, 4 and 0 escapes. Explain that these are injected faults, not an estimate of a model's error rate.
9. Open `evidence/demo/07_release_preserved/preservation.json`. A failed later change did not replace the baseline release. Show `05_retry_exhausted/report.json` and `06_ontology_drift/report.json` for bounded retries and version control.
10. Show the real development defect in `evidence/session/development_defect.json`, the actual semantic-repair context in `live_repair_prompt.txt`, and the recorded AI provenance. Explain which work happened in this ChatGPT session and which parts the CLI replays.
11. Run the controller regression suite:

    ```bash
    python3 -m unittest discover -s ontology_pipeline/tests -v
    ```

For a fresh AI candidate, copy a run's `grounded_prompt.txt` into an accessible model, save only its JSON response as a new candidate file, and run:

```bash
python3 ontology_pipeline/pipeline.py path/to/new_candidate.json --output ontology_pipeline/evidence/fresh_candidate
```

If it is rejected, supply Prompt 05 plus that candidate and `attempt_01/feedback.json` to the model. Submit the replacement to the same controller. Stop after three attempts. If access or rate limits prevent generation, preserve evidence and notify Fanchao promptly; omitting demos requires his permission. Do not describe a recorded replay as a new model response.

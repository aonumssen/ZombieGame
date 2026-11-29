# Ontology controlled AI development of the Zombie Game Simulation Framework

Anthony Numssen  
CPS3100  
November 28 2026

I implemented a development pipeline that uses a versioned ontology to constrain AI proposals, checks the resulting game behavior, returns specific feedback, and accepts a change only after every required gate passes. The pipeline is executable with Python's standard library. Its saved demos include a rejected ontology, invalid and repaired AI artifacts, a valid feature change, failed changes that preserve an existing release, and a comparison with the checks removed.

The central design decision is to give the AI a small, explicit contract and require evidence before accepting its output. An ontology describes what the game concepts mean and which relationships are valid. Tests then check temporal behavior that a class hierarchy cannot establish. Together they control both the meaning of a proposal and its observable effects.

## 1 Scope and implemented simulation

The existing Outbreak Last Light project has a playable ten-level campaign and Stage 3 target-based parallel event processing. This submission adds `ontology_pipeline/` alongside that code. It does not replace the playable game or claim that its policies have already been integrated into the desktop interface.

The demo retains a nontrivial subset: fourteen civilians, a player, pursuing zombies, infection conversion, rescue, range-limited shooting, reinforcements, loss conditions, checkpoint continuation, ten levels, and equivalent serial and threaded event computation. A player must rescue eight civilians per level. Zombie counts initially follow `3 + 2 * (level - 1)`. Clearing Level 10 while alive wins the campaign. The feature-change demo increases the increment to three while preserving the other requirements.

The world is a 50 by 50 integer grid. One tick moves each zombie one grid unit toward its nearest eligible target; ties use IDs. Civilians remain stationary in this reduced model. A shot reaches six Manhattan units. Contact contributes 35 infection points. A player receives at most one group hit of 25 health per tick. Infection is capped at 100. A civilian rescued during a tick is removed from infection eligibility. Death takes precedence over a simultaneous final rescue. These decisions are explicit assumptions recorded in `requirements.json`.

The new framework generates declarative policies rather than executing arbitrary model-written code. The AI also authored the controller, engine, tests and documentation during this session, but those files become trusted infrastructure before candidate evaluation. Extending the pipeline to accept arbitrary generated Python would require additional review and isolation; the present implementation does not provide that execution path.

## 2 Every pipeline step and its design

This is a hybrid process: requirements, ontology design and AI generation happen in the development session; the controller automates validation, feedback, retries and release. Running the CLI replays recorded AI artifacts. It does not secretly make new model calls.

| Step | Work and artifact | Control and failure route |
| --- | --- | --- |
| 1 Capture requirements | Convert the assignment and existing behavior into R01 through R13 in `requirements.json`. | Record measurable acceptance criteria and simplifying assumptions before generation. Conflicts return to requirements review. |
| 2 Resolve meaning | State competency questions and ordering decisions. | Decide what counts as a civilian, valid rescue, victory and infection before asking for implementation. Unresolved semantics block a baseline. |
| 3 Propose the ontology | Produce named classes, inheritance, disjointness, typed relationships and event cardinalities. Save each proposal. | Preserve `v0_rejected.json` and its RDF export rather than overwriting failed work. |
| 4 Validate and freeze the ontology | Check superclass references, hierarchy cycles, contradictory named classes, property declarations, event specifications and competency questions. Pin ontology, requirement and mapping hashes. | A contradiction or changed baseline hash blocks generation and release. The lock is an AI-authored project baseline, not a human approval signature. |
| 5 Plan the change and trace it | Map every requirement to named structural checks or behavior tests in `traceability.json`. Identify affected fields. | The candidate must reproduce the trusted mapping exactly. The mapping is checked against frozen hashes. |
| 6 Compile the grounded prompt | Combine the implementation prompt, complete frozen ontology, requirements and mapping. Save `grounded_prompt.txt`. | Every candidate has an inspectable input context. Future generations can use the saved prompt with any accessible model. |
| 7 Obtain an AI proposal | The current assistant supplies a candidate containing its version, policy, typed example graph and traceability. Preserve the raw artifact. | Accept only the documented JSON envelope. Treat model output as proposed data. |
| 8 Validate structure and meaning | Check exact fields, primitive types, ten level rows, bounds, rescue-goal alignment, graph consistency, event participant types and cardinality. | Return C01 through C08 or G01 through G07. A structurally invalid proposal never reaches release. |
| 9 Execute behavior checks | Run T01 through T13, including full campaign completion, edge cases, serial versus threaded replay, checkpoint continuation and population invariants. | Any failure returns a named counterexample. Passing a language-model review cannot override a failed check. |
| 10 Repair with bounded feedback | Give the candidate and saved machine feedback to the AI. Evaluate its replacement against the same frozen contract. | Stop after at most three candidate attempts. Exhausting the budget leaves the current release intact and escalates the unresolved issue to the developer. |
| 11 Analyze change impact | Compare policy fields with the prior candidate or existing accepted release and record the changed fields. | This small framework reruns the entire thirteen-check suite. It does not rely on a model's prediction that an unrelated test is unnecessary. |
| 12 Accept and preserve evidence | Atomically replace `release.json` only after all gates pass. Save input candidates, diagnostics, tests, ontology exports, timestamps and content hashes. Upload the submission artifacts to GitHub. | A rejected change cannot replace an earlier accepted release. Evidence remains available for inspection and replay. |

Steps 8 through 10 form the feedback loop. Steps 4 and 12 define its boundaries: the AI can revise a candidate, but a normal repair cannot rewrite the requirement baseline or declare itself accepted. The CLI implements steps 4 through 12 around the already saved artifacts; steps 1 through 3 are represented by the actual authored and retained requirements and ontology versions.

The order avoids two problems. First, testing an implementation before agreeing on terms can produce tests that encode the wrong game. Second, ontology consistency alone does not establish correct execution over time. Therefore the process validates meaning before evaluating behavior and requires both results before acceptance.

## 3 Ontology and its executable meaning

The canonical ontology is `ontologies/v1.json`. `ontology.py` exports its class and relationship axioms to `v1.ttl`, using OWL vocabulary. The JSON representation also stores campaign constants and competency questions used by the local controller. The campaign constants and temporal rules are not claimed to be automatically expressed or proved by the Turtle export.

| Concept | Meaning and constraint |
| --- | --- |
| Thing | Root of the named hierarchy. |
| Agent | Parent of Human and Zombie. |
| Human | Parent of Player and Civilian. Human is disjoint with Zombie in one snapshot. |
| Player and Civilian | Separate Human classes. Neither is inferred to be the other. |
| Event | Parent of RescueEvent, InfectionEvent and ShotEvent; disjoint with Agent. |
| RescueEvent | Exactly one Player source and exactly one Civilian target. |
| InfectionEvent | Exactly one Zombie source and exactly one Civilian target. |
| ShotEvent | Exactly one Player source and exactly one Zombie target. |
| Campaign and Level | A Campaign can relate to a Level through `hasLevel`. The ten-level requirement is a separately checked campaign rule. |

The interpreter computes transitive superclass closure. For example, a node declared Civilian is inferred to be Human, Agent and Thing. It rejects an instance that becomes both Human and Zombie. It checks property domains and ranges, existing referenced nodes, and exactly one eligible source and target for each event. The candidate must demonstrate all three event types.

This is more than field validation. A RescueEvent with a Zombie target contains a known Agent and can satisfy the general `target` property range. It still fails because the event-specific target must be Civilian. Inheritance also permits Player wherever Agent is required without duplicating every superclass declaration.

Conversion is a transition between snapshots. The civilian's historical record becomes infected and the engine creates a zombie with a new ID. An infection event links the original civilian to the contact that caused conversion. The ontology does not simultaneously classify the same current individual as both Human and Zombie. A snapshot of eligible source zombies prevents a newly converted zombie from causing another conversion in the same tick.

Five stored competency questions check that Civilian implies Human, Player implies Agent, Zombie does not imply Human, RescueEvent does not imply Agent, and ShotEvent implies Event. The deliberately inconsistent ontology example adds Zombie as another superclass of Civilian. That makes Civilian unsatisfiable under the Human/Zombie disjointness rule, and the local checker rejects the proposal.

OWL gives formal meaning to classes, properties and individuals [1]. Its open-world interpretation does not by itself treat absent values as a data-entry error. This implementation deliberately uses closed-world validation for complete candidate records and event participants. SHACL is a standard for validating RDF graphs against shapes [2], but this project does not use a SHACL engine. Its dependency-free interpreter implements only the documented hierarchy, disjointness, domain/range and participant-cardinality subset. It is not a general OWL reasoner, and a successful local check is not a proof of arbitrary OWL consistency.

## 4 What is controlled and why it works

### Meaning and requirement drift

A vague request such as "add rescues" leaves an AI free to treat any nearby agent as rescuable. The ontology fixes that decision: rescue requires a Player and a Civilian. General property checks and event-specific checks jointly reject a zombie target. A fixed rescue goal and versioned hashes also make an accidental change from eight to nine rescues visible.

This control is effective because acceptance does not depend on whether the model remembers its earlier explanation. The controller recomputes the checks for the submitted artifact. Its limitation is the baseline itself: if an important concept is omitted from the ontology or the requirements are wrong, internal consistency will not correct the specification.

### State transitions and gameplay correctness

The class hierarchy cannot determine when Level 10 has actually been cleared or which result wins when rescue and death occur together. Independent candidate acceptance checks therefore exercise complete ten-level progression, repeated rescue, simultaneous final rescue and death, impossible rescue, shooting and conversion. They compare concrete states and event records rather than a model's claim that the feature works.

The tests are independent of the candidate data, but the same assistant authored the trusted infrastructure. That is not independent human verification. A correlated misunderstanding in the ontology, engine and oracle can still survive, so the submission provides their full text for review.

### Population accounting

The invariant checker requires `active + rescued + infected = 14`, requires the rescue counter to equal the number of rescued civilians, and requires the conversion counter to equal the infected count. It also requires `zombies = initial zombies + conversions + spawns - kills`, unique IDs, health in 0 through 100 and infection in 0 through 100.

These equalities directly expose duplicated rescues and missing conversion bookkeeping. They are checked in focused examples and fifty seeded runs of twenty ticks each. This supplies 1,000 tick checks per property-test execution, not an exhaustive proof over all possible game states.

### Determinism and atomicity

Workers receive a frozen contact snapshot and compute per-civilian integer totals. The caller orders civilian commits by ID, and event-source selection uses a deterministic order. The serial and threaded versions use the same contact function. Consequently scheduling cannot change the mathematical total or commit sequence for the tested operation. Three seeds with twelve ticks each compare both complete states and ordered event lists.

The tick operates on a deep copy and returns the new state only after computation succeeds. An injected failure occurs before the result is returned. Therefore a failure leaves the caller's original state unchanged, provided the caller uses this public interface and does not mutate its own state concurrently. Tests exercise this guarantee in both backends. Threads demonstrate backend equivalence; no speedup claim is made.

### Change containment and release safety

The candidate can choose only bounded declarative values. Unknown fields are rejected and no candidate is evaluated as Python. A normal proposal cannot edit tests or change the frozen ontology through its data envelope. The harder-campaign change affects only `policy.levels`; all tests are rerun.

For an initially absent release, the controller creates a release only after structural checks and every behavior check succeed. If a release already exists, a rejected candidate never reaches the replacement operation. The controller writes an accepted payload to a temporary file and uses an atomic replace. This establishes a process-level safety property: under the trusted-controller assumptions, a failed candidate cannot become the newly accepted release. It is not a claim about crash-durable filesystem transactions or hostile changes to the controller.

The SHA256 lock detects baseline drift when the lock remains trusted. An attacker or careless developer who replaces both a baseline and its lock can bypass that protection. Repository review and permissions are therefore part of the trust boundary; hashes are not approval signatures.

### Time and review effort

The pipeline limits candidate attempts to three and gives exact gate IDs and counterexamples. This makes an unsuccessful repair cycle finite and gives the developer a concrete next action. A naive loop can repeatedly rephrase a broad prompt without identifying which rule failed. The saved prompts and artifacts also make later review less dependent on memory.

The process adds specification and test-maintenance effort. Local validation took roughly a tenth of a second in three smoke measurements; exact timings and platform are in `summary.json`. These are controller timings only. There are no measured model token costs, developer-time savings or productivity percentages.

## 5 Demonstrations with concrete results

Run `python3 ontology_pipeline/demo.py` from the repository root. No API key or external model call is needed for replay. Each subdirectory under `evidence/demo/` retains the actual candidate and feedback for every attempt.

| Demo | Input and observed outcome |
| --- | --- |
| Ontology revision | `v0_rejected.json` makes Civilian both Human and Zombie and is rejected. `v1.json` passes the local ontology checks. Inferred civilian types are Agent, Civilian, Human and Thing. |
| Accepted implementation | `accepted.json` passes structural checks and all thirteen behavior checks; one candidate is accepted. |
| Semantic repair | `wrong_target.json` fails G07 because `rescue_example.target` requires Civilian. After the feedback was inspected in this conversation, the assistant supplied `repaired.json` with target `c01`. The second candidate passes. The actual expanded repair prompt and response are retained under `evidence/session/`. |
| Behavioral repair | `early_victory.json` passes structural checks but fails T01 with `level 9: won`. The saved corrected candidate restores `win_level` to 10 and passes. This is a replay of a deliberately injected early-victory fault. |
| Valid feature change | `harder.json` changes zombie progression from 3, 5, 7 ... 21 to 3, 6, 9 ... 30. Its prior baseline is accepted first. Impact identifies `levels`; all thirteen behavior checks pass. |
| Retry exhaustion | Three invalid candidates consume the retry budget. No new release is created. |
| Ontology drift | A copied ontology changes the rescue goal to nine without updating the frozen baseline. L01 rejects the run before candidate evaluation. |
| Release preservation | Accept the baseline, then propose early victory in the same output directory. The new proposal is rejected; the prior release bytes are unchanged. |
| Concrete gameplay | One threaded tick rescues one civilian, converts one civilian, kills one zombie and emits three valid typed events. The zombie population remains three because one conversion balances one kill. Before and after states, the event graph and a state hash are saved in `gameplay.json`. |

A genuine engine defect was also found during development. Source selection originally excluded all IDs beginning with `converted_`, including zombies converted on previous ticks. The next-tick conversion regression raised `ValueError: min() iterable argument is empty`. The repair freezes the full eligible zombie snapshot and uses that same snapshot for contact amounts and source selection. The observed failure and correction are documented in `development_defect.json`; it is distinct from the seeded faults used below.

The controller regression suite contains twelve tests and passes. The existing Stage 3 game suite contains nineteen tests and also passes. Each accepted candidate additionally passes thirteen behavior checks; those counts refer to different suites and should not be added as though they were independent experimental observations.

## 6 Comparison with naive AI driven development

The naive process is: submit a broad game prompt, accept the answer because it appears plausible, and repair visible problems informally. Prompt 07 provides that broad request. This submission does not claim to have run a blind trial of that prompt against a separate model. Instead, it provides a paired fault-injection ablation: all four controller configurations evaluate the same nine deliberately faulty proposals.

| Configuration | Faulty proposals that would be accepted out of nine |
| --- | ---: |
| No executable gates | 9 |
| Static structure and ontology checks only | 4 |
| Behavior checks only | 4 |
| Full static and behavior pipeline | 0 |

The five structure or meaning faults are an unknown class, a zombie rescue target, a missing event participant, an unexpected envelope field and rescue-goal drift. The four temporal or progression faults are early victory, repeated rescue, victory despite death and flat difficulty at one level. `ablation.json` records every static diagnostic and every failed behavior test.

This is a rigorous comparison of acceptance mechanisms on fixed inputs: the AI model, input fault and candidate content do not change across configurations. A no-gate process accepts every proposal by construction, so it supplies no evidence that these particular faults are likely under a real naive prompt. The full pipeline's zero escapes applies to these nine faults, not all future AI mistakes. The sample is small and intentionally chosen to exercise implemented controls. No statistical significance or general model error-rate reduction is claimed.

The ablation explains why both gates are necessary. Types cannot establish a ten-step temporal objective. Conversely, gameplay tests can all pass while a candidate's example rescue graph has the wrong participant type or an undeclared envelope field. Removing either kind of check admits faults that the other does not observe.

## 7 Prompts and AI provenance

All eight major prompts are printed in full in `PROMPTS.md` and available individually in `prompts/`. They cover requirements, ontology construction, implementation, review, repair, feature changes, the naive comparison prompt and evidence reporting. The implementation prompt is expanded with the complete ontology, requirements and mapping in each run's `grounded_prompt.txt`.

The accessible AI was the ChatGPT Codex assistant in the active conversation. It authored the code, ontology and candidate artifacts. The runtime did not independently expose a precise model identifier, and no free-tier API service was contacted. Replaying the demos requires no new model subscription or model access. For another live generation, paste the saved grounded prompt into an available model, save its JSON response, and pass that file to `pipeline.py`.

Prompt templates describe the complete intended role instructions; their presence does not imply eight independent API calls. The actual repair context combines Prompt 05, the rejected candidate and the observed G07 feedback. `ai_provenance.json` explains the sequence and distinguishes current-session AI authorship, recorded replay, and injected faults. No model-limit condition occurred that required contacting Fanchao.

For live use, an access or rate-limit failure is a process stop condition: preserve completed artifacts and notify Fanchao immediately through an authorized contact route. If no model can be accessed, request Fanchao's permission before omitting demos. A replay should never be misreported as a fresh generation.

## 8 Reproduction and submission contents

From the GitHub repository root:

```bash
python3 ontology_pipeline/demo.py
python3 -m unittest discover -s ontology_pipeline/tests -v
python3 -m unittest discover -v
```

The last command runs the existing repository's root game tests. The local project mirror also contains the Stage 3 copy; its nineteen tests were checked with `python3 -m unittest discover -s zombie_game_stage3 -v`.

For one semantic repair demonstration:

```bash
python3 ontology_pipeline/pipeline.py ontology_pipeline/candidates/wrong_target.json ontology_pipeline/candidates/repaired.json --output ontology_pipeline/evidence/class_demo
```

For a rejected proposal, which returns exit status 1:

```bash
python3 ontology_pipeline/pipeline.py ontology_pipeline/candidates/early_victory.json --output ontology_pipeline/evidence/rejected_demo
```

Submission repository: https://github.com/aonumssen/ZombieGame/tree/ontology-development-pipeline/ontology_pipeline

The submitted folder includes source code, this report, the full prompts, raw candidates, both ontology revisions and their Turtle exports, frozen baseline hashes, requirement mappings, regression tests and intermediate demo outcomes. `evidence/manifest.json` records file hashes so a reviewer can identify the exact submitted artifacts. Local smoke-test timing will vary; the acceptance decisions and state hashes should reproduce with the same input artifacts.

## References

1. W3C. OWL 2 Web Ontology Language Primer Second Edition. 11 December 2012. https://www.w3.org/TR/owl2-primer/ . Accessed November 28 2026.
2. W3C. Shapes Constraint Language SHACL. 20 July 2017. https://www.w3.org/TR/shacl/ . Accessed November 28 2026.

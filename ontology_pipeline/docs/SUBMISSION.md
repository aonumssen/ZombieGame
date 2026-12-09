# Midterm #2

**Using ontology to guide AI development of the Zombie Game**

Anthony Numssen  
CPS3100  
November 28 2026

For this stage of Outbreak Last Light, I built a pipeline that checks AI suggestions before they become accepted changes. The ontology defines the game's main concepts and the relationships between them. The tests check whether those rules hold while the game runs. If either check fails, the pipeline saves the problem and gives the AI specific feedback for a repair.

The goal is to make AI development easier to follow and verify. A suggestion that looks reasonable can still rescue the wrong type of character, count a civilian twice, or end the campaign too early. This pipeline gives those mistakes a clear place to be caught. The submission includes the code, prompts, ontology versions, test results and examples of accepted and rejected changes.

## 1 The game used for the demos

The existing game already has a playable ten-level campaign and parallel event processing from Stage 3. I kept this assignment's demo in a separate folder, `ontology_pipeline/`, so its development steps can be reproduced without opening the desktop game. Its policies have not been added to the desktop interface.

The smaller simulation still has fourteen civilians, a player, pursuing zombies, rescue, infection, shooting and reinforcements. It also supports checkpoints and serial or threaded contact processing. The player needs eight rescues to clear each level and must survive Level 10 to win. Starting zombie counts follow `3 + 2 * (level - 1)`, which gives three zombies on Level 1 and twenty-one on Level 10. One demo changes the increase from two to three zombies per level.

To keep the examples manageable, the demo uses a 50 by 50 grid and fixed ticks. Zombies move one unit toward the nearest eligible target; IDs break ties. Civilians stay in place. Shots reach six Manhattan units, meaning the horizontal distance plus the vertical distance. Contact adds 35 infection points, up to a maximum of 100. The player can take one group hit of 25 health per tick.

I also made two ordering rules explicit. Rescuing a civilian takes priority over infecting that civilian in the same tick. However, if the player dies while making the final rescue, the result is a loss. These assumptions are saved in `requirements.json`, where they can be reviewed alongside the other rules.

For each proposed change, the AI supplies a JSON policy containing values and example relationships. The controller does not execute that response as Python. AI helped write the engine, controller, tests and documentation too, but those files are held fixed while candidate policies are checked.

## 2 The complete pipeline

The process has twelve steps. Requirements, ontology design and AI responses are developed in the conversation. The Python controller then checks the saved proposals, records feedback and decides whether a change can be accepted. Replaying a demo uses those saved responses without making another model call.

### Step 1 Write down the requirements

Start with the assignment and the existing game's behavior. Turn them into numbered requirements, R01 through R13, in `requirements.json`. Each requirement needs something that can be checked, such as winning only after Level 10 or counting each rescued civilian once. Record the simplifying assumptions at the same time. Conflicting requirements must be resolved before implementation.

### Step 2 Agree on what the terms mean

Decide what a civilian, zombie, rescue and completed level mean. Also decide which action happens first when events overlap. The ontology includes competency questions: small questions that show whether it represents the intended meaning. For example, is every civilian a human? Can a rescue event itself be an agent?

### Step 3 Build the ontology

Describe the classes, their parent classes and the relationships they can have. State which classes cannot describe the same individual and which participants each event requires. Save the proposals so failed examples remain available. This submission includes a deliberately inconsistent example in `v0_rejected.json` and a consistent version in `v1.json`, along with their RDF exports.

### Step 4 Check and freeze the starting specification

Check the ontology for missing references, inheritance cycles, contradictory classes and invalid event definitions. Run the competency questions. Then save SHA256 hashes of the ontology, requirements and test mapping in `approved.lock.json`. Later runs compare against those hashes. A changed specification stops the run until it is reviewed. The lock is an AI-authored starting specification, not evidence of a human approval signature.

### Step 5 Connect requirements to checks

Use `traceability.json` to map each requirement to the checks that support it. For example, R01 connects the campaign goal to tests T01 and T11. The candidate must include the same mapping, and the controller checks the mapping's saved hash. This makes it possible to see what supports a claim and what a proposed change might affect.

### Step 6 Give the AI the full context

Combine the implementation prompt with the complete ontology, requirements and mapping. Save the result as `grounded_prompt.txt`. The AI then has the actual rules in front of it, and a reviewer can see the context supplied for generation.

### Step 7 Save the AI's proposal

The response must contain exactly `candidate_id`, `ontology_version`, `policy`, `graph` and `traceability`. Save the response before checking it. At this point it is a proposal, even if the AI says it works.

### Step 8 Check its format and meaning

Check field names, data types, all ten level records, allowed values and the rescue goal. Then check the example graph against the ontology: are its classes valid, do referenced nodes exist, and does each event have the right participants? Failures receive a named diagnostic, such as G07 for an invalid event participant. A candidate that fails here cannot be accepted.

### Step 9 Test the game behavior

Run T01 through T13. These cover the full campaign, increasing difficulty, repeated rescues, simultaneous rescue and death, conversion, shooting, population accounting, serial and threaded results, failed ticks and checkpoint continuation. Save the result of each check. An AI review cannot overrule a failed executable test.

### Step 10 Repair the proposal using the feedback

Give the AI the rejected candidate and its actual diagnostics. Ask for a corrected candidate while keeping the specification and tests fixed. Check the replacement through the same process. Allow at most three candidates in one run; if none passes, stop and leave the earlier accepted version in place. The developer can then review the unresolved problem.

### Step 11 Review what changed

Compare the policy fields with the previous candidate or accepted release. Record the affected fields. Since this framework is small, rerun all thirteen behavior checks instead of relying on a prediction about which tests matter. The harder-campaign demo changes only `policy.levels`.

### Step 12 Accept the change and keep the evidence

Only after every required check passes does the controller replace `release.json`. It writes a temporary file first and uses an atomic replacement, so a rejected change cannot overwrite the accepted version. Keep the candidates, feedback, test results, ontology exports, timestamps and hashes. Upload the submission and its intermediate results to GitHub.

Steps 8 through 10 are the repair loop. Steps 4 and 12 keep that loop under control: the AI can correct a proposal, but a routine repair cannot rewrite the rules or approve itself. The command-line controller carries out the checks around the saved requirements, ontology and AI responses. It does not automatically conduct the conversations in steps 1 through 3 or generate a new AI response during a replay.

The order matters. Checking code against an unclear specification can produce passing tests for the wrong game. On the other hand, a consistent ontology cannot establish that the game progresses correctly over time. The pipeline needs both a clear model and behavior checks.

## 3 How the ontology works

The main ontology is in `ontologies/v1.json`. The controller uses this file for its local checks. `ontology.py` also exports the class and relationship definitions to OWL Turtle in `v1.ttl`. Campaign values and ordering rules remain in the JSON specification and behavior tests; the Turtle export does not prove those rules.

| Class or relationship | Rule used in this project |
| --- | --- |
| Thing | The root class. |
| Agent | Parent of Human and Zombie. |
| Human | Parent of Player and Civilian. A current Human cannot also be a Zombie. |
| Player and Civilian | Separate kinds of Human; one does not imply the other. |
| Event | Parent of RescueEvent, InfectionEvent and ShotEvent. An Event cannot also be an Agent. |
| RescueEvent | Exactly one Player source and one Civilian target. |
| InfectionEvent | Exactly one Zombie source and one Civilian target. |
| ShotEvent | Exactly one Player source and one Zombie target. |
| Campaign and Level | `hasLevel` connects a Campaign to a Level. A separate campaign check requires ten levels. |

The interpreter follows inheritance through the hierarchy. Declaring something a Civilian also makes it a Human, Agent and Thing. It then checks whether any of those classifications conflict. In ontology terms, Human and Zombie are *disjoint*: they cannot both describe the same current individual.

The event rules go beyond checking that a target exists. For example, a zombie is a valid Agent, so it fits the broad range of the `target` property. But it is still an invalid target for a RescueEvent, which specifically needs a Civilian. The checker also requires exactly one source and one target. These participant counts are the event's cardinality constraints.

Conversion needs some care because a civilian can become a zombie over time. The engine keeps the civilian's historical record as infected and creates a new zombie ID. It does not label one current individual both Human and Zombie. Contact calculations use a saved snapshot of the eligible zombies, so a zombie created during that tick cannot immediately cause another conversion.

The five competency questions check that Civilian implies Human, Player implies Agent, Zombie does not imply Human, RescueEvent does not imply Agent, and ShotEvent implies Event. In the intentionally invalid ontology, Civilian also inherits from Zombie. Since Civilian already inherits from Human, that definition contradicts the disjointness rule and is rejected.

OWL provides a formal way to describe classes, properties and individuals [1]. It uses an open-world interpretation: missing information is not automatically an error. For these candidate files, the controller needs complete records, so it uses closed-world checks and rejects missing participants. SHACL is a standard for checking RDF graphs against constraints [2]. This project uses a small Python interpreter rather than a SHACL engine. It supports the inheritance, disjointness, domain, range and participant checks described here, rather than full OWL reasoning.

## 4 What the pipeline controls

### Keeping the meaning of the game consistent

A broad instruction such as "add rescues" does not explain exactly who can rescue whom. The ontology answers that question before implementation. The same rule is checked for every submitted candidate, so acceptance does not depend on the AI remembering an earlier explanation. The rescue-goal check and saved hashes also catch an unreviewed change from eight rescues to nine.

This works only as well as the starting specification. If a requirement is missing or incorrect, a consistent implementation can still do the wrong thing. That is why the requirements, assumptions and ontology are all included for review.

### Checking decisions that happen over time

A class hierarchy cannot tell whether the player reached Level 10 or died during the final rescue. The behavior tests exercise those situations directly. They also try repeated rescues, impossible rescue goals, shooting and infection conversion, then compare the resulting states and events with the expected results.

The candidate cannot rewrite these tests. However, the same assistant helped write the tests, engine and ontology. A misunderstanding shared by all three could survive the checks. Keeping the tests separate from the candidate helps control changes, but it does not replace human review.

### Keeping population counts correct

After updates, the invariant checker requires:

- `active + rescued + infected = 14`
- The rescue counter equals the number of rescued civilians.
- The conversion counter equals the number of infected civilians.
- `zombies = initial zombies + conversions + spawns - kills`
- Entity IDs are unique, and health and infection stay between 0 and 100.

These checks catch problems such as awarding the same rescue twice or creating a zombie without recording the conversion. Besides the focused examples, the property check runs fifty seeds for twenty ticks each, giving 1,000 tick checks per execution. That covers more situations than one demonstration, although it is not an exhaustive proof.

### Getting repeatable results and handling failed work

The serial and threaded versions use the same contact function and the same snapshot. Contact amounts are integers, source selection is ordered, and the caller applies civilian updates by ID. For this operation, worker scheduling cannot change the totals or the order of updates. The replay test compares complete states and ordered event lists across three seeds and twelve ticks per seed.

Each tick works on a deep copy. The caller receives the new state only after the work succeeds. If computation raises an error, the original state remains available without a partial update. The tests inject a failure before the result is returned in both backends. This guarantee assumes the caller uses that interface and does not change the original state concurrently. The threads demonstrate equal results; the project does not claim they make this small demo faster.

### Limiting what a proposed change can affect

The AI response contains data with a fixed set of fields. Unknown fields are rejected, and the response is never run as Python. A candidate therefore cannot use its normal input to edit the tests or ontology. The harder-campaign example changes the level data and still has to pass every behavior check.

The release rule is straightforward: a candidate reaches the replacement operation only after all checks pass. If it fails earlier, an existing release stays untouched. The preservation demo checks that its bytes are unchanged. Atomic replacement protects this acceptance step, but it is not a guarantee of disk durability after a system crash.

Likewise, the SHA256 lock detects changed files only while the lock itself is trusted. Someone who changes both the specification and its lock can bypass that check. Repository permissions and review still matter; a hash is not a signature of approval.

### Making repairs easier to follow

A failed test names the problem, such as `level 9: won`, instead of leaving the developer with a general impression that something is wrong. The AI can work from that example, and the three-attempt limit prevents an open-ended repair loop. Saved prompts and responses also make it easier to explain how a change was produced.

There is a cost to setting up and maintaining these checks. Three local validation measurements took roughly a tenth of a second each; the exact values and platform are in `summary.json`. Those measurements cover the controller only. They do not measure AI response time, token cost or developer time saved.

## 5 Demos and actual outcomes

Run `python3 ontology_pipeline/demo.py` from the repository root to reproduce the saved scenarios. The replay needs no API key or additional model call. Each run saves the candidate it checked and the feedback it returned.

| Demo | What happened |
| --- | --- |
| Ontology check | The inconsistent `v0_rejected.json` fails because Civilian becomes both Human and Zombie. `v1.json` passes. Civilian is correctly inferred to be Agent, Civilian, Human and Thing. |
| Accepted policy | `accepted.json` passes the format and ontology checks, followed by all thirteen behavior checks. It is accepted on the first attempt. |
| Wrong rescue target | `wrong_target.json` tries to rescue a zombie. G07 rejects it. After that feedback was read in the conversation, the assistant changed the target to civilian `c01` in `repaired.json`. The second attempt passes. The actual repair context and response are in `evidence/session/`. |
| Early victory | `early_victory.json` passes the structural checks but fails T01 with `level 9: won`. Restoring `win_level` to 10 passes the checks. This example replays a deliberately added fault. |
| Harder levels | `harder.json` changes zombie counts from 3, 5, 7 ... 21 to 3, 6, 9 ... 30. The controller first accepts the original policy, then records `levels` as the changed field. All thirteen behavior checks pass. |
| Three failed attempts | Three invalid candidates use up the retry limit. No new release is created. |
| Changed ontology | A copy changes the rescue goal to nine without updating the saved specification. L01 stops the run before candidate evaluation. |
| Preserved release | After accepting the original policy, the controller rejects an early-victory change. The earlier release stays byte-for-byte identical. |
| Gameplay example | One threaded tick rescues a civilian, converts another and kills a zombie. It produces three valid typed events. The zombie count stays at three because one conversion balances one kill. `gameplay.json` includes both states, the event graph and a state hash. |

The checks also found a real bug while this framework was being built. Source selection excluded every zombie ID starting with `converted_`, including zombies converted on earlier ticks. A later conversion then raised `ValueError: min() iterable argument is empty`. The fix uses the same frozen zombie snapshot for contact amounts and source selection. `development_defect.json` records that failure and repair separately from the deliberately faulty examples.

The twelve controller regression tests pass, as do the nineteen existing Stage 3 game tests. Accepted candidates also pass thirteen behavior checks. These are separate suites with different purposes, so their counts should not be treated as independent experimental samples.

## 6 Comparison with development without these controls

For comparison, consider a process where the developer gives the AI a broad game request, accepts a plausible answer and fixes problems as they become visible. Prompt 07 is an example of that request. I did not run a separate blind model trial with it. Instead, I compared the checks using the same nine deliberately faulty proposals. This is a fault-injection ablation: remove one part of the checking process and see which faults get through.

| Checks used | Faulty proposals accepted out of nine |
| --- | ---: |
| No executable checks | 9 |
| Format and ontology checks only | 4 |
| Behavior checks only | 4 |
| Both kinds of checks | 0 |

Five faults concern the structure or meaning of a proposal: an unknown class, a zombie rescue target, a missing event participant, an extra response field and a changed rescue goal. Four concern behavior or progression: early victory, duplicate rescues, victory despite death and a level where difficulty stops increasing. `ablation.json` lists the diagnostics and failed tests for every case.

The comparison holds the candidate files fixed, so different AI responses cannot explain the difference between configurations. With no checks, all nine are accepted by definition. Static checks alone miss four behavior faults. Behavior checks alone miss four faults in the submitted structure and example graph. Combining the checks blocks all nine in this sample.

These results show why the two checks serve different purposes. Knowing the correct event types does not establish that victory occurs at the right time. Likewise, passing gameplay tests does not make an incorrectly typed example graph valid. Each catches mistakes the other does not examine.

The result is limited to these nine chosen faults. It does not estimate how often an AI would make them, prove that future mistakes will all be caught, or establish a statistically significant improvement in model quality. The measured improvement is in the acceptance process for these inputs.

## 7 Prompts and how AI was used

`PROMPTS.md` contains all eight major prompts, also saved individually in `prompts/`. They cover requirements, ontology design, implementation, review, repair, a feature change, the broad comparison request and evidence reporting. Each run's `grounded_prompt.txt` records the implementation prompt with the full ontology, requirements and mapping attached.

The AI available for this work was the ChatGPT Codex assistant in the project conversation. It helped produce the code, ontology, tests, policies and written explanation. A precise model identifier was not independently exposed by the runtime, and no external free-tier API was called. The command-line demos replay saved AI responses; they do not generate new ones.

The prompt templates are reusable instructions, not a record of eight separate API calls. The actual semantic-repair context includes Prompt 05, the rejected candidate and the observed G07 message. `ai_provenance.json` records that sequence. The templates and documentation were later edited for readability; saved session prompts, responses and original demo evidence were kept as recorded.

To try a new response, give a model the saved grounded prompt, save its JSON output and submit that file to `pipeline.py`. If access or rate limits interrupt live work, save what is complete and notify Fanchao immediately through an authorized contact route. If no model is available, obtain his permission before leaving out demos. No such access problem occurred during this work.

## 8 Running and reviewing the submission

The work is available on the `ontology-development-pipeline` branch:

https://github.com/aonumssen/ZombieGame/tree/ontology-development-pipeline/ontology_pipeline

From that branch's repository root, run:

```bash
python3 ontology_pipeline/demo.py
python3 -m unittest discover -s ontology_pipeline/tests -v
python3 -m unittest discover -v
```

The final command runs the existing game tests at the repository root. In the local project mirror, the Stage 3 copy was checked with `python3 -m unittest discover -s zombie_game_stage3 -v`.

To show a rejected rescue target followed by its repair:

```bash
python3 ontology_pipeline/pipeline.py ontology_pipeline/candidates/wrong_target.json ontology_pipeline/candidates/repaired.json --output ontology_pipeline/evidence/class_demo
```

To show early victory being rejected, with exit status 1:

```bash
python3 ontology_pipeline/pipeline.py ontology_pipeline/candidates/early_victory.json --output ontology_pipeline/evidence/rejected_demo
```

The folder includes the source, report, complete prompts, candidates, ontology versions, Turtle exports, requirement mappings and intermediate results. `evidence/manifest.json` records the submitted file hashes. Timings will vary across machines, but the acceptance decisions and state hashes should reproduce with the same inputs.

## References

1. W3C. OWL 2 Web Ontology Language Primer Second Edition. 11 December 2012. https://www.w3.org/TR/owl2-primer/ . Accessed November 28 2026.
2. W3C. Shapes Constraint Language SHACL. 20 July 2017. https://www.w3.org/TR/shacl/ . Accessed November 28 2026.

# Midterm #2

**Complete prompts for the Zombie Game pipeline**

These prompts cover the main development tasks. They were edited for readability after the original demos. The saved session records and demo prompts remain unchanged, so they still show what was recorded during those runs.

Each run saves its full implementation context in `grounded_prompt.txt`. The actual semantic-repair context and response are in `evidence/session/live_repair_prompt.txt` and `live_repair_response.json`. The eight templates below are reusable instructions, not a record of eight separate model API calls.

## 1 Requirements

```text
Help me turn the Outbreak Last Light assignment and existing game rules into numbered requirements.

Keep the ten-level campaign, eight rescues per level, increasing zombie counts, survival needed for victory, infection conversion, separate storage code and repeatable event processing. Point out cases where the order of events could change the result, such as dying during the final rescue.

For each requirement, explain how to check it. List any assumptions or unanswered questions. Include competency questions that we can use to check the ontology. Do not write code yet. If a suggestion would change an agreed rule, identify it as a change request.
```

## 2 Ontology design

```text
Use requirements.json and the current ontology to propose the next version of the game's ontology.

Include Thing, Agent, Human, Player, Civilian, Zombie, Event, RescueEvent, InfectionEvent, ShotEvent, Level and Campaign. Define their parent classes, classes that cannot overlap, and relationships with clear domains and ranges. State how many participants each event needs. Include campaign rules and competency questions.

The main event rules are simple: a player rescues a civilian, a zombie infects a civilian, and a player shoots a zombie. Player and Civilian are separate kinds of Human. An individual cannot be both Human and Zombie in the same snapshot. Represent conversion as a change over time rather than assigning contradictory current types.

Return JSON in the format used by ontologies/v1.json, followed by a short explanation of the changes. Do not change the saved approval lock.
```

## 3 Implementation

```text
Write a JSON campaign policy for the Zombie Game pipeline using the ontology and requirements below.

Return only one JSON object with exactly these fields: candidate_id, ontology_version, policy, graph and traceability. This response is data, not executable code. Leave engine.py, checks.py, requirements.json, ontology.py and the lock unchanged.

The policy must contain rescue_goal, win_level, rescue_once, loss_precedence and levels. Provide ten level records, numbered 1 through 10. Each record needs integer values for level, zombies and spawn_interval. Start with three zombies and increase the count at every level. Spawn intervals must be integers from two to six and must never increase between levels.

Require eight unique civilian rescues per level. The player must survive, and victory comes only after clearing Level 10. In graph, include examples of all three event types with participants described by types and links. Copy the agreed requirement-to-test mapping exactly into traceability.

Follow the supplied ontology and requirements when choosing values. If they conflict, stop and explain the conflict instead of guessing.
```

## 4 Review

```text
Check this candidate against the agreed ontology, requirements and test specification.

Look for inconsistent classes, incorrect event participants or participant counts, a wrong ontology version, and missing requirement-to-test links. Check ten-level progression, increasing difficulty, duplicate rescues, simultaneous death and final rescue, conversion counts, repeatable results and whether a failed tick leaves state untouched.

For each problem, name the requirement or check, identify the candidate field and give a concrete example of what goes wrong. Suggest the smallest correction that addresses it. Do not change the acceptance tests to make the candidate pass. A positive review cannot override a failed executable check.
```

## 5 Repair

```text
Fix the candidate below using the attached feedback.

Keep the agreed ontology, requirement-to-test mapping and unrelated policy values unchanged. Return the complete corrected JSON candidate. Separately explain what you changed and cite the failed check or test ID that led to each correction.

Do not weaken a test, edit the lock, add an undeclared class or change what a requirement means. If the fix needs a change to the agreed rules, explain that as a change request. A run allows at most three candidate attempts in total.
```

## 6 Harder campaign

```text
Make this agreed change to the campaign: keep three zombies on Level 1, then add three zombies per level instead of two.

Keep ten levels, eight rescues per level, the current spawn intervals and the survival rules. First identify the requirements and fields affected. Then return a replacement JSON candidate with the complete, unchanged requirement-to-test mapping. Run all the existing checks.

Changing the rescue goal or an ontology class would need a separate ontology revision and review of the starting specification before implementation.
```

## 7 Broad comparison request

```text
Make a small Zombie Game that runs without a window. Give it ten increasingly difficult levels, civilian rescue, infection, shooting, save and load, and a choice of serial or threaded contact processing. Return a working implementation.
```

## 8 Reporting the results

```text
Write up what happened in the saved pipeline runs.

For each run, identify the input, check results, any failed requirement or test IDs, the repair and the final outcome. Include the release hash when a candidate was accepted.

Clearly distinguish AI responses from faults added deliberately for testing. Use the recorded results; do not invent model calls, response times, costs, sample sizes or statistical claims. Explain which conclusions follow from the controller's design and assumptions, and which apply only to the examples that were tested.
```

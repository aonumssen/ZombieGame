"""Small deterministic simulation used to develop and test campaign policies.

AI output is declarative JSON, never executable Python. Integer contact events
are processed from a snapshot; one caller commits after every worker succeeds.
"""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json


def new_world(policy, level=1, seed=7):
    row = policy["levels"][level - 1]
    return {"level": level, "tick": 0, "status": "running", "health": 100,
            "player": [0, 0], "seed": seed, "rescued": 0, "initial_civilians": 14,
            "spawned": 0, "converted": 0, "killed": 0,
            "civilians": [{"id": f"c{i:02}", "x": 3 + i, "y": 4, "infection": 0, "status": "active"} for i in range(14)],
            "zombies": [{"id": f"z{i:03}", "x": 30 + i, "y": 30} for i in range(row["zombies"])],
            "initial_zombies": row["zombies"]}


def _contacts(job):
    civilian, zombies = job
    return civilian["id"], sum(35 for z in sorted(zombies, key=lambda x: x["id"])
                               if abs(civilian["x"] - z["x"]) + abs(civilian["y"] - z["y"]) <= 1)


def tick(world, policy, *, move=(0, 0), shoot=None, backend="serial", fault=False):
    if backend not in ("serial", "threads"):
        raise ValueError("unknown backend")
    if world["status"] != "running":
        return deepcopy(world), []
    out, events = deepcopy(world), []
    px, py = world["player"]
    px, py = max(0, min(49, px + move[0])), max(0, min(49, py + move[1]))
    out["player"] = [px, py]
    # A shot removes at most one zombie and requires Manhattan range <= 6.
    if shoot:
        for zombie in list(out["zombies"]):
            if zombie["id"] == shoot and abs(zombie["x"] - px) + abs(zombie["y"] - py) <= 6:
                out["zombies"].remove(zombie)
                out["killed"] += 1
                events.append({"kind": "ShotEvent", "source": "player", "target": shoot})
                break
    # Pursuit is deterministic; a seed controls stable lateral offset at spawn.
    for zombie in out["zombies"]:
        targets = [("player", px, py)] + [(c["id"], c["x"], c["y"]) for c in out["civilians"] if c["status"] == "active"]
        _, tx, ty = min(targets, key=lambda t: (abs(t[1] - zombie["x"]) + abs(t[2] - zombie["y"]), t[0]))
        if zombie["x"] != tx:
            zombie["x"] += 1 if tx > zombie["x"] else -1
        elif zombie["y"] != ty:
            zombie["y"] += 1 if ty > zombie["y"] else -1
    contact_zombies = tuple(deepcopy(out["zombies"]))
    jobs = [(c, contact_zombies) for c in out["civilians"] if c["status"] == "active"]
    if backend == "threads":
        with ThreadPoolExecutor(max_workers=3) as executor:
            amounts = dict(executor.map(_contacts, jobs))
    else:
        amounts = dict(map(_contacts, jobs))
    if fault:
        raise RuntimeError("injected worker failure before commit")
    # Rescue takes precedence over infection for that civilian in this tick.
    for civilian in sorted(out["civilians"], key=lambda c: c["id"]):
        if civilian["status"] == "rescued" and not policy["rescue_once"] and [civilian["x"], civilian["y"]] == [px, py]:
            out["rescued"] += 1
        if civilian["status"] != "active":
            continue
        if [civilian["x"], civilian["y"]] == [px, py]:
            civilian["status"] = "rescued"
            out["rescued"] += 1
            events.append({"kind": "RescueEvent", "source": "player", "target": civilian["id"]})
        else:
            civilian["infection"] = min(100, civilian["infection"] + amounts.get(civilian["id"], 0))
            if civilian["infection"] >= 100:
                civilian["status"] = "infected"
                out["converted"] += 1
                out["zombies"].append({"id": "converted_" + civilian["id"], "x": civilian["x"], "y": civilian["y"]})
                source = min(z["id"] for z in contact_zombies if abs(z["x"] - civilian["x"]) + abs(z["y"] - civilian["y"]) <= 1)
                events.append({"kind": "InfectionEvent", "source": source, "target": civilian["id"]})
    # Converted zombies cannot deal damage until the next tick.
    existing = {z["id"] for z in world["zombies"]}
    if any(z["id"] in existing and abs(z["x"] - px) + abs(z["y"] - py) <= 1 for z in out["zombies"]):
        out["health"] = max(0, out["health"] - 25)
    out["tick"] += 1
    interval = policy["levels"][out["level"] - 1]["spawn_interval"]
    if out["tick"] % interval == 0:
        out["spawned"] += 1
        out["zombies"].append({"id": f'spawn_{out["spawned"]:04}', "x": 49, "y": (out["seed"] + out["tick"]) % 50})
    active = sum(c["status"] == "active" for c in out["civilians"])
    lost = out["health"] == 0 or out["rescued"] + active < policy["rescue_goal"]
    cleared = out["rescued"] >= policy["rescue_goal"]
    def victory():
        return "won" if out["level"] >= policy["win_level"] else "level_cleared"
    if policy["loss_precedence"]:
        out["status"] = "lost" if lost else victory() if cleared else "running"
    else:
        out["status"] = victory() if cleared else "lost" if lost else "running"
    return out, events


def next_level(world, policy):
    if world["status"] != "level_cleared" or world["level"] >= 10:
        raise ValueError("only a cleared nonfinal level can advance")
    return new_world(policy, world["level"] + 1, world["seed"])


def checkpoint(world):
    return json.loads(json.dumps(world, sort_keys=True))


def invariant_errors(world):
    errors = []
    counts = {s: sum(c["status"] == s for c in world["civilians"]) for s in ("active", "rescued", "infected")}
    if sum(counts.values()) != world["initial_civilians"] or counts["rescued"] != world["rescued"] or counts["infected"] != world["converted"]:
        errors.append("I01 civilian conservation")
    if len(world["zombies"]) != world["initial_zombies"] + world["converted"] + world["spawned"] - world["killed"]:
        errors.append("I02 zombie accounting")
    ids = [c["id"] for c in world["civilians"]] + [z["id"] for z in world["zombies"]]
    if len(ids) != len(set(ids)):
        errors.append("I03 unique entity identifiers")
    if not 0 <= world["health"] <= 100 or any(not 0 <= c["infection"] <= 100 for c in world["civilians"]):
        errors.append("I04 bounded health and infection")
    return errors

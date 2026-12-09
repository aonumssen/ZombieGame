"""Behavior checks that stay fixed while AI proposals are evaluated."""
from copy import deepcopy
from engine import new_world, tick, next_level, checkpoint, invariant_errors

TEST_IDS = [f"T{i:02}" for i in range(1, 14)]


def acceptance(policy):
    def rescue(world, count):
        for c in [c for c in world["civilians"] if c["status"] == "active"][:count]:
            c["x"], c["y"] = world["player"]
        return tick(world, policy)[0]

    def campaign():
        world = new_world(policy)
        for level in range(1, 11):
            assert world["level"] == level and world["health"] == 100
            world = rescue(world, 8)
            assert world["status"] == ("won" if level == 10 else "level_cleared"), f"level {level}: {world['status']}"
            assert not invariant_errors(world)
            if level < 10:
                world = next_level(world, policy)

    def difficulty():
        rows = policy["levels"]
        assert rows[0]["zombies"] == 3
        assert all(b["zombies"] > a["zombies"] and b["spawn_interval"] <= a["spawn_interval"] for a, b in zip(rows, rows[1:])), "difficulty must increase at each level"

    def rescue_once():
        world = rescue(new_world(policy), 1)
        world, _ = tick(world, policy)
        assert world["rescued"] == 1 and not invariant_errors(world), "a civilian was rescued twice"

    def loss_first():
        world = new_world(policy, 10)
        world["health"] = 25
        world["zombies"][0].update(x=0, y=0)
        world = rescue(world, 8)
        assert world["health"] == 0 and world["status"] == "lost", "death must beat final rescue"

    def rescue_beats_infection():
        world = new_world(policy)
        world["zombies"][0].update(x=0, y=0)
        world["civilians"][0].update(x=0, y=0, infection=99)
        world, _ = tick(world, policy)
        assert world["civilians"][0]["status"] == "rescued" and world["converted"] == 0

    def conversion():
        world = new_world(policy)
        world["civilians"][0].update(x=20, y=20, infection=99)
        world["zombies"][0].update(x=20, y=20)
        world, events = tick(world, policy)
        assert world["converted"] == 1 and world["civilians"][0]["status"] == "infected"
        assert any(e["kind"] == "InfectionEvent" for e in events)
        assert not invariant_errors(world)

    def shooting():
        world = new_world(policy)
        distant, _ = tick(world, policy, shoot="z000")
        assert distant["killed"] == 0
        world["zombies"][0].update(x=3, y=0)
        killed, _ = tick(world, policy, shoot="z000")
        assert killed["killed"] == 1 and not invariant_errors(killed)

    def replay():
        for seed in (3, 7, 19):
            a = new_world(policy, seed=seed)
            a["zombies"][0].update(x=4, y=4)
            b = deepcopy(a)
            for _ in range(12):
                a, ea = tick(a, policy)
                b, eb = tick(b, policy, backend="threads")
                assert a == b and ea == eb and not invariant_errors(a)

    def rollback():
        for backend in ("serial", "threads"):
            world = new_world(policy)
            before = deepcopy(world)
            try:
                tick(world, policy, backend=backend, fault=True)
            except RuntimeError:
                pass
            else:
                raise AssertionError("injected failure did not propagate")
            assert world == before

    def persistence():
        world = new_world(policy)
        for _ in range(4):
            world, _ = tick(world, policy)
        restored = checkpoint(world)
        for _ in range(7):
            world, events = tick(world, policy)
            restored, replayed = tick(restored, policy)
            assert world == restored and events == replayed

    def freeze():
        world = rescue(new_world(policy, 10), 8)
        assert tick(world, policy, move=(1, 1))[0] == world
        try:
            next_level(world, policy)
        except ValueError:
            pass
        else:
            raise AssertionError("advanced past final level")

    def impossible_rescue():
        world = new_world(policy)
        for c in world["civilians"][:7]:
            c.update(x=25, y=25, infection=99)
        world["zombies"][0].update(x=25, y=25)
        world, _ = tick(world, policy)
        assert world["status"] == "lost" and world["converted"] == 7

    def properties():
        for seed in range(50):
            world = new_world(policy, 1 + seed % 10, seed)
            for step in range(20):
                world, _ = tick(world, policy, move=(step % 2, (step + seed) % 2))
                assert not invariant_errors(world), invariant_errors(world)

    names = ["ten level campaign", "increasing difficulty", "rescue exactly once", "loss precedence", "rescue priority", "infection conversion", "shoot range and accounting", "serial threaded replay", "failure atomicity", "checkpoint continuation", "terminal freeze", "impossible rescue loss", "50 seeded invariant runs"]
    functions = [campaign, difficulty, rescue_once, loss_first, rescue_beats_infection, conversion, shooting, replay, rollback, persistence, freeze, impossible_rescue, properties]
    results = []
    for identifier, name, function in zip(TEST_IDS, names, functions):
        try:
            function()
            results.append({"id": identifier, "name": name, "passed": True})
        except Exception as error:
            results.append({"id": identifier, "name": name, "passed": False, "detail": f"{type(error).__name__}: {error}"})
    return results


from universe import Universe
from agent import Agent


def createUniverse(seed=42, curiosity=100):
    universe = Universe(6, 5, seed=seed)

    universe.addAgent(
        Agent("A", (2, 2), personality={
            "curiosity": curiosity,
            "caution": 25,
            "hungerSensitivity": 50
        })
    )

    universe.addAgent(
        Agent("B", (4, 3), hunger=60)
    )

    universe.addFood(6)

    return universe


def state(universe):
    return (
        universe.width,
        universe.height,
        universe.tick,
        tuple(tuple(row) for row in universe.world),
        tuple(
            (
                agent.getID(),
                agent.getPosition(),
                agent.getEnergy(),
                agent.getHunger(),
                agent.isAlive(),
                tuple(sorted(agent.personality.items())),
                frozenset(agent.visitedPositions),
                tuple(agent.positionHistory)
            )
            for agent in universe.agents
        ),
        frozenset(universe.actedAgents),
        universe.rng.getstate()
    )


def demoDeterminism():
    universeA = createUniverse()
    universeB = createUniverse()

    print("DEMO 6: LAPLACE'S DEMON")

    print("Initial states identical:",
          state(universeA) == state(universeB))

    for _ in range(10):
        command = input(
            "Enter to advance both universes, Q to stop: "
        )

        if command.lower() == "q":
            break

        universeA.runAutonomousTick()
        universeB.runAutonomousTick()

        print("\n===== UNIVERSE A =====")
        universeA.display()

        print("\n===== UNIVERSE B =====")
        universeB.display()

        identical = state(universeA) == state(universeB)

        print("Complete states identical:", identical)

        assert identical

    print("Identical initial conditions produced "
          "identical outcomes.")

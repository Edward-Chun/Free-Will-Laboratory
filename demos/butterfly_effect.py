
from demos.determinism import createUniverse


def demoButterflyEffect():
    universeA = createUniverse(curiosity=50)
    universeB = createUniverse(curiosity=49)

    print("DEMO 7: SENSITIVITY TO INITIAL CONDITIONS")
    print("Universe A: Curiosity = 50")
    print("Universe B: Curiosity = 49")
    print("All other initial conditions are identical.")

    for _ in range(10):
        command = input(
            "Enter to advance both universes, Q to stop: "
        )

        if command.lower() == "q":
            break

        universeA.runAutonomousTick()
        universeB.runAutonomousTick()

        print(f"\n===== TICK {universeA.tick} =====")

        for agentA, agentB in zip(
            universeA.agents, universeB.agents
        ):
            print(f"Agent {agentA.getID()}:")
            print(f"  Universe A: {agentA.getPosition()}")
            print(f"  Universe B: {agentB.getPosition()}")

        print("\n===== UNIVERSE A =====")
        universeA.display()

        print("\n===== UNIVERSE B =====")
        universeB.display()

    print("A small change can cross a decision threshold.")
    print("This is not proof of mathematical chaos.")


from universe import Universe
from agent import Agent


def demoAutonomy():
    universe = Universe(8, 6, seed=42)

    universe.addAgent(Agent("A", (2, 2)))
    universe.addAgent(Agent("B", (5, 3), hunger=70))
    universe.addAgent(Agent("C", (4, 4), energy=15))

    universe.addFood(12)

    print("DEMO 3: AUTONOMOUS DECISION MAKING")
    universe.display()

    for _ in range(10):
        command = input(
            "Press Enter to advance time or Q to stop: "
        )

        if command.lower() == "q":
            break

        previousPositions = {
            agent.getID(): agent.getPosition()
            for agent in universe.agents
        }

        universe.runAutonomousTick()
        universe.display()

        for agent in universe.agents:
            previous = previousPositions[agent.getID()]
            current = agent.getPosition()

            print(
                f"Agent {agent.getID()}: "
                f"{previous} -> {current}"
            )

    print("\nThe agents acted without human intervention.")
    print("Does autonomous behavior imply free will?")

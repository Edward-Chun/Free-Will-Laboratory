
from universe import Universe
from agent import Agent
from direction import Direction


def demoSurvival():
    universe = Universe(5, 5, seed=42)

    agent = Agent("A", (2, 2), energy=10, hunger=70)
    universe.addAgent(agent)

    # Place food directly above the agent.
    universe.world[1][2] = "F"

    print("DEMO 2: SURVIVAL AND METABOLISM")
    universe.display()

    input("Press Enter to consume food...")

    universe.moveAgent(agent, Direction.UP)
    universe.step()
    universe.display()

    print("Food restores energy and reduces hunger.")

    input("Press Enter to simulate starvation...")

    while agent.isAlive():
        universe.step()

        print(
            f"Tick: {universe.tick:2} | "
            f"Energy: {agent.getEnergy():3} | "
            f"Hunger: {agent.getHunger():3} | "
            f"Alive: {agent.isAlive()}"
        )

    print("\nThe agent has died after exhausting its energy.")
    print("Its existence is constrained by biological laws.")

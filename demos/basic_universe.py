
from universe import Universe
from agent import Agent
from direction import Direction


def demoBasicUniverse():
    universe = Universe(8, 5, seed=42)

    agentA = Agent("A", (2, 2))
    agentB = Agent("B", (5, 3))

    universe.addAgent(agentA)
    universe.addAgent(agentB)
    universe.addFood(8)

    print("DEMO 1: THE UNIVERSE")
    print("A = Agent | F = Food | . = Empty space\n")

    universe.display()

    input("Press Enter to move Agent A right...")

    universe.moveAgent(agentA, Direction.RIGHT)
    universe.step()
    universe.display()

    input("Press Enter to move Agent B up...")

    universe.moveAgent(agentB, Direction.UP)
    universe.step()
    universe.display()

    print("Every agent exists within the laws of the universe.")


from universe import Universe
from agent import Agent
from direction import Direction


def demoMemory():
    universe = Universe(5, 5, seed=42)

    agent = Agent("A", (2, 2))
    universe.addAgent(agent)

    print("DEMO 5: MEMORY AND EXPERIENCE")
    universe.display()

    print("Initial decision:",
          agent.decideAction(universe).name)

    input("Press Enter to move up and return...")

    universe.moveAgent(agent, Direction.UP)
    universe.step()

    universe.moveAgent(agent, Direction.DOWN)
    universe.step()

    universe.display()

    print("Position history:", agent.positionHistory)
    print("Visited positions:", agent.visitedPositions)

    input("Press Enter to observe the next decision...")

    print("New decision:",
          agent.decideAction(universe).name)

    universe.runAutonomousTick()
    universe.display()

    print("Past experience influences present decisions.")

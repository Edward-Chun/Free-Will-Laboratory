
from universe import Universe
from agent import Agent


def demoPersonality():
    personalities = {
        "Curious": {
            "curiosity": 100,
            "caution": 25,
            "hungerSensitivity": 50
        },
        "Passive": {
            "curiosity": 10,
            "caution": 25,
            "hungerSensitivity": 50
        },
        "Cautious": {
            "curiosity": 100,
            "caution": 100,
            "hungerSensitivity": 50
        }
    }

    print("DEMO 4: PERSONALITY AND INDIVIDUALITY")

    for name, personality in personalities.items():
        universe = Universe(5, 5, seed=42)

        agent = Agent(
            name,
            (2, 2),
            energy=40,
            hunger=20,
            personality=personality
        )

        universe.addAgent(agent)

        print(f"\n===== {name.upper()} AGENT =====")

        for trait, value in personality.items():
            print(f"{trait}: {value}")

        print(f"Initial position: {agent.getPosition()}")
        print(f"Energy: {agent.getEnergy()}")
        print(f"Hunger: {agent.getHunger()}")

        input("\nPress Enter to observe its decision...")

        direction = agent.decideAction(universe)
        print(f"Decision: {direction.name}")

        universe.runAutonomousTick()
        universe.display()

    print("Same circumstances. Different personalities.")
    print("Are their decisions free or predetermined?")

import time
import copy
from universe import Universe
from agent import Agent


def create_universe():
    u = Universe(8, 8, seed=1)

    u.addAgent(Agent(1, (1, 1), personality={
        "curiosity": 100,
        "caution": 25,
        "hungerSensitivity": 50,
        "generosity": 90,
        "aggression": 10
    }))

    u.addAgent(Agent(2, (5, 5), personality={
        "curiosity": 100,
        "caution": 25,
        "hungerSensitivity": 50,
        "generosity": 10,
        "aggression": 90
    }))

    u.addFood(12)
    u.saveHistory()
    return u


def show(u):
    print("\n" + "=" * 45)
    print(f"UNIVERSE | TICK {u.tick}")
    print("=" * 45)

    grid = copy.deepcopy(u.world)

    for agent in u.agents:
        if agent.isAlive():
            x, y = agent.getPosition()
            grid[y][x] = str(agent.getID())

    print("    " + " ".join(str(x) for x in range(u.width)))

    for y, row in enumerate(grid):
        print(f"{y:2}  " + " ".join(row))

    print("\nAgents:")
    for a in u.agents:
        print(
            f"  #{a.getID()} | Position: {a.getPosition()}"
            f" | Energy: {a.getEnergy()}"
            f" | Hunger: {a.getHunger()}"
            f" | Alive: {a.isAlive()}"
        )

    print("\nLegend: Numbers = Agents | F = Food | . = Empty")


def run_ticks(u, count, delay=0.5):
    for _ in range(count):
        u.runAutonomousTick()

        print("\033[2J\033[H", end="", flush=True)

        show(u)

        time.sleep(delay)



def predict(u, count):
    print(f"\nLAPLACE'S DEMON: Predicting {count} ticks ahead...")

    prediction = u.predictFuture(count)

    print(f"Current tick: {u.tick}")
    print(f"Predicted tick: {prediction.tick}")

    show(prediction)

    return prediction.getState()


def verify_prediction(u, count):
    before = u.getState()
    prediction = u.predictFuture(count).getState()
    unchanged = before == u.getState()

    for _ in range(count):
        u.runAutonomousTick()

    actual = u.getState()

    print("\n" + "=" * 45)
    print("LAPLACE'S DEMON — PREDICTION TEST")
    print("=" * 45)
    print("Original state unchanged by prediction:",
          unchanged)
    print("Prediction matches actual future:",
          prediction == actual)

    show(u)


def replay_experiment(u):
    if u.tick < 1:
        print("Run the simulation first.")
        return

    start_tick = u.tick
    original = u.getState()

    count = 5
    for _ in range(count):
        u.runAutonomousTick()

    future = u.getState()

    print(f"\nOriginal future reached tick {u.tick}.")
    print(f"Rewinding to tick {start_tick}...")

    u.rewind(start_tick)

    print("Replaying identical conditions...")

    for _ in range(count):
        u.runAutonomousTick()

    print("\n" + "=" * 45)
    print("DETERMINISM EXPERIMENT")
    print("=" * 45)
    print("Same initial conditions:", u.history[start_tick] == original
          if start_tick < len(u.history) else u.getState() == original)
    print("Same future:", u.getState() == future)

    show(u)


def branch_experiment(u):
    if u.tick < 1:
        print("Run the simulation first.")
        return

    start_tick = u.tick
    count = 5

    original_future = u.predictFuture(count).getState()

    print(f"\nOriginal predicted future: tick {start_tick + count}")

    agent = u.getAgentByID(1)
    if agent is None:
        print("Agent 1 not found.")
        return

    print("\nChanging Agent 1's curiosity from",
          agent.personality["curiosity"], "to 0.")

    agent.personality["curiosity"] = 0

    # Replace current branch-point snapshot with the modified state.
    u.history[-1] = u.getState()

    for _ in range(count):
        u.runAutonomousTick()

    changed_future = u.getState()

    print("\n" + "=" * 45)
    print("ALTERNATIVE TIMELINE EXPERIMENT")
    print("=" * 45)
    print("Original future equals changed future:",
          original_future == changed_future)

    print("\nA different outcome is possible when")
    print("the initial conditions are changed.")
    show(u)


def main():
    u = create_universe()

    while True:
        print("\n" + "=" * 45)
        print("  DETERMINISTIC UNIVERSE")
        print("  PHILOSOPHY FINAL PRESENTATION")
        print("=" * 45)
        print("1. Display universe")
        print("2. Advance one tick")
        print("3. Advance multiple ticks")
        print("4. Predict the future")
        print("5. Verify Laplace's Demon")
        print("6. Rewind to a tick")
        print("7. Deterministic replay experiment")
        print("8. Alternative timeline experiment")
        print("9. Reset universe")
        print("0. Exit")

        choice = input("\nSelect an option: ").strip()

        try:
            if choice == "1":
                show(u)

            elif choice == "2":
                run_ticks(u, 1)

            elif choice == "3":
                count = int(input("How many ticks? "))
                if count < 0:
                    raise ValueError("Ticks cannot be negative")
                run_ticks(u, count)

            elif choice == "4":
                count = int(input("Predict how many ticks? "))
                predict(u, count)

            elif choice == "5":
                count = int(input("Verify how many ticks? "))
                verify_prediction(u, count)

            elif choice == "6":
                tick = int(input("Rewind to tick: "))
                u.rewind(tick)
                show(u)

            elif choice == "7":
                replay_experiment(u)

            elif choice == "8":
                branch_experiment(u)

            elif choice == "9":
                u = create_universe()
                print("Universe reset.")

            elif choice == "0":
                break

            else:
                print("Invalid option.")

        except (ValueError, TypeError) as e:
            print("Error:", e)


if __name__ == "__main__":
    main()

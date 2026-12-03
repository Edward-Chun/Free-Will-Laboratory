
import unittest

from agent import Agent
from universe import Universe
from direction import Direction


class TestPersonality(unittest.TestCase):

    def make_world(self, personality, energy=80, hunger=0,
                    food_position=None):
        world = Universe(5, 5, seed=42)
        agent = Agent(
            1, (2, 2),
            energy=energy,
            hunger=hunger,
            personality=personality
        )
        world.addAgent(agent)

        if food_position is not None:
            x, y = food_position
            world.world[y][x] = "F"

        return world, agent

    def test_01_default_personality(self):
        agent = Agent(1, (0, 0))

        self.assertEqual(agent.personality["curiosity"], 100)
        self.assertEqual(agent.personality["caution"], 25)
        self.assertEqual(agent.personality["hungerSensitivity"], 50)

    def test_02_custom_personality(self):
        personality = {
            "curiosity": 75,
            "caution": 40,
            "hungerSensitivity": 90
        }
        agent = Agent(1, (0, 0), personality=personality)
        self.assertEqual(agent.personality, personality)

    def test_03_invalid_personality(self):
        invalid = {
            "curiosity": 150,
            "caution": 50,
            "hungerSensitivity": 50
        }

        with self.assertRaises(ValueError):
            Agent(1, (0, 0), personality=invalid)

    def test_04_missing_trait(self):
        invalid = {
            "curiosity": 50,
            "caution": 50
        }

        with self.assertRaises((TypeError, ValueError)):
            Agent(1, (0, 0), personality=invalid)

    def test_05_personality_copy(self):
        personality = {
            "curiosity": 50,
            "caution": 50,
            "hungerSensitivity": 50
        }

        agent = Agent(1, (0, 0), personality=personality)
        personality["curiosity"] = 0

        self.assertEqual(agent.personality["curiosity"], 50)

    def test_06_high_hunger_sensitivity(self):
        personality = {
            "curiosity": 100,
            "caution": 25,
            "hungerSensitivity": 90
        }

        world, agent = self.make_world(
            personality,
            hunger=40,
            food_position=(3, 2)
        )

        # Threshold = 80 - 0.6(90) = 26
        self.assertEqual(
            agent.decideAction(world),
            Direction.RIGHT
        )

    def test_07_low_hunger_sensitivity(self):
        personality = {
            "curiosity": 100,
            "caution": 25,
            "hungerSensitivity": 10
        }

        world, agent = self.make_world(
            personality,
            hunger=40,
            food_position=(3, 2)
        )

        # Threshold = 74; agent should explore UP instead
        self.assertEqual(
            agent.decideAction(world),
            Direction.UP
        )

    def test_08_high_caution(self):
        personality = {
            "curiosity": 100,
            "caution": 90,
            "hungerSensitivity": 50
        }

        world, agent = self.make_world(
            personality,
            energy=35
        )

        # Rest threshold = 10 + 0.4(90) = 46
        self.assertEqual(
            agent.decideAction(world),
            Direction.WAIT
        )

    def test_09_low_caution(self):
        personality = {
            "curiosity": 100,
            "caution": 10,
            "hungerSensitivity": 50
        }

        world, agent = self.make_world(
            personality,
            energy=35
        )

        # Rest threshold = 14; agent should explore
        self.assertEqual(
            agent.decideAction(world),
            Direction.UP
        )

    def test_10_high_curiosity(self):
        personality = {
            "curiosity": 90,
            "caution": 25,
            "hungerSensitivity": 50
        }

        world, agent = self.make_world(personality)

        self.assertEqual(
            agent.decideAction(world),
            Direction.UP
        )

    def test_11_low_curiosity(self):
        personality = {
            "curiosity": 20,
            "caution": 25,
            "hungerSensitivity": 50
        }

        world, agent = self.make_world(personality)

        self.assertEqual(
            agent.decideAction(world),
            Direction.WAIT
        )

    def test_12_food_priority_over_caution(self):
        personality = {
            "curiosity": 20,
            "caution": 90,
            "hungerSensitivity": 90
        }

        world, agent = self.make_world(
            personality,
            energy=15,
            hunger=80,
            food_position=(3, 2)
        )

        self.assertEqual(
            agent.decideAction(world),
            Direction.RIGHT
        )

    def test_13_deterministic_decisions(self):
        personality = {
            "curiosity": 80,
            "caution": 40,
            "hungerSensitivity": 70
        }

        world, agent = self.make_world(
            personality,
            hunger=60,
            food_position=(3, 2)
        )

        first = agent.decideAction(world)

        for _ in range(10):
            self.assertEqual(agent.decideAction(world), first)

    def test_14_decision_does_not_move_agent(self):
        personality = {
            "curiosity": 100,
            "caution": 25,
            "hungerSensitivity": 50
        }

        world, agent = self.make_world(personality)
        initial_position = agent.getPosition()
        initial_energy = agent.getEnergy()
        initial_tick = world.tick

        agent.decideAction(world)

        self.assertEqual(agent.getPosition(), initial_position)
        self.assertEqual(agent.getEnergy(), initial_energy)
        self.assertEqual(world.tick, initial_tick)

    def test_15_autonomous_tick(self):
        personality = {
            "curiosity": 100,
            "caution": 25,
            "hungerSensitivity": 90
        }

        world, agent = self.make_world(
            personality,
            energy=80,
            hunger=70,
            food_position=(3, 2)
        )

        world.runAutonomousTick()

        self.assertEqual(agent.getPosition(), (3, 2))
        self.assertEqual(agent.getEnergy(), 97)
        self.assertEqual(agent.getHunger(), 42)
        self.assertEqual(world.tick, 1)
        self.assertFalse(world.hasFood((3, 2)))


if __name__ == "__main__":
    unittest.main(verbosity=2)

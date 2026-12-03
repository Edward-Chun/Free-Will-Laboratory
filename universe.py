import copy
import random
from agent import Agent
from direction import Direction
from action import Action

class Universe:
    def __init__(self, width, height, seed=None):
        if not isinstance(width, int) or not isinstance(height, int):
            raise TypeError("Invalid Type")
        if width < 1 or height < 1:
            raise ValueError("Invalid Size")
        self.width = width
        self.height = height
        self.rng = random.Random(seed)
        self.agents = []
        self.tick = 0
        self.actedAgents = set()
        self.world = [["." for _ in range(self.width)]
                    for _ in range(self.height)]
        self.history = []
    
    def addFood(self, amount):
        available = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if self.world[y][x] == "." and not self.isOccupied((x, y))
            ]
        if amount < 0 or amount > len(available):
            raise ValueError("Not enough space for food")
        positions = self.rng.sample(available, amount)
        for x, y in positions:
            self.world[y][x] = "F"
    
    def addAgent(self, agent):
        if not self.isValidPosition(agent.getPosition()):
            raise ValueError("Invalid agent position")
        for a in self.agents:
            if agent.getID() == a.getID() or agent.getPosition() == a.getPosition():
                raise ValueError("ID or Position already taken")
        self.agents.append(agent)
    
    def display(self):
        displayWorld = copy.deepcopy(self.world)
        print("===== DETERMINISTIC UNIVERSE =====")
        print(f"Tick: {self.tick}")
        print(f"Population: {len(self.agents)}")
        for agent in self.agents:
            x, y = agent.getPosition()
            displayWorld[y][x] = "A"
        for i in range(self.height):
            print()
            for j in range(self.width):
                print(displayWorld[i][j],end=" ")
        print()
        print()
        for agent in self.agents:
            x, y = agent.getPosition()
            print(f"----- Agent {agent.getID()} -----")
            print(f"Position: ({x}, {y})")
            print(f"Energy: {agent.getEnergy()}")
            print(f"Hunger: {agent.getHunger()}")
            print(f"Alive: {agent.isAlive()}")
            print()
    
    def isValidPosition(self, position):
        x, y = position
        return (
            isinstance(x, int)
            and isinstance(y, int)
            and 0 <= x < self.width
            and 0 <= y < self.height
        )
    
    def isOccupied(self, position):
        for agent in self.agents:
            if agent.getPosition() == position:
                return True
        return False
    
    def moveAgent(self, agent, direction):
        if not isinstance(direction, Direction):
            raise TypeError("Direction must be a Direction enum")
        if not agent in self.agents:
            raise ValueError("Invalid Agent")
        if not agent.isAlive():
            return False
        if agent.getID() in self.actedAgents:
            return False
        newPosition = agent.getProposedPosition(direction)
        if not self.isValidPosition(newPosition):
            return False
        if direction == Direction.WAIT:
            self.actedAgents.add(agent.getID())
            return True
        if self.isOccupied(newPosition):
            return False
        agent.setPosition(newPosition)
        agent.rememberPosition()
        self.actedAgents.add(agent.getID())
        agent.updateEnergy(-2)
        self.consumeFood(agent)
        return True
    
    def step(self):
        self.tick += 1
        for agent in self.agents:
            agent.applyMetabolism()
        self.actedAgents.clear()
    
    def hasFood(self, position):
        if not self.isValidPosition(position):
            raise ValueError("Invalid Position")
        x, y = position
        return self.world[y][x] == "F"
    
    def consumeFood(self, agent):
        if not agent.isAlive():
            return False
        if self.hasFood(agent.getPosition()):
            x, y = agent.getPosition()
            self.world[y][x] = "."
            agent.updateEnergy(20)
            agent.updateHunger(-30)
            return True
        return False
    
    def runAutonomousTick(self):
        for agent in self.agents:
            if agent.isAlive():
                socialDecision = agent.decideSocialAction(self)
                if socialDecision is not None:
                    decision, targetID = socialDecision
                    if decision == Action.SHARE:
                        self.shareEnergy(agent, self.getAgentByID(targetID))
                    elif decision == Action.STEAL:
                        self.stealEnergy(agent, self.getAgentByID(targetID))
                else:
                    direction = agent.decideAction(self)
                    self.moveAgent(agent, direction)
        self.step()
        self.saveHistory()
    
    def getAdjacentAgents(self, agent):
        adjacentAgents = []
        x1, y1 = agent.getPosition()
        for a in self.agents:
            if a is agent or not a.isAlive():
                continue
            
            x2, y2 = a.getPosition()
            d = abs(x1 - x2) + abs(y1 - y2)
            if d == 1:
                adjacentAgents.append(a)
        return adjacentAgents
    
    def shareEnergy(self, giver, receiver):
        if giver not in self.agents or receiver not in self.agents:
            return False
        if not giver.isAlive() or not receiver.isAlive():
            return False
        if not receiver in self.getAdjacentAgents(giver):
            return False
        if giver.getID() in self.actedAgents:
            return False
        if (giver.personality.get("generosity") >= 60
            and giver.getEnergy() >= 60
            and receiver.getEnergy() <= 40
            ):
            t = min(10, giver.getEnergy(), 100 - receiver.getEnergy())
            giver.updateEnergy(-t)
            receiver.updateEnergy(t)
            self.actedAgents.add(giver.getID())
            return True
        return False
    
    def stealEnergy(self, thief, victim):
        if thief not in self.agents or victim not in self.agents:
            return False
        if not thief.isAlive() or not victim.isAlive():
            return False
        if not victim in self.getAdjacentAgents(thief):
            return False
        if thief.getID() in self.actedAgents:
            return False
        if (thief.personality.get("aggression") >= 70
            and thief.getEnergy() <= 40
            and victim.getEnergy() >= 30
            ):
            t = min(10, victim.getEnergy(), 100 - thief.getEnergy())
            thief.updateEnergy(t)
            victim.updateEnergy(-t)
            self.actedAgents.add(thief.getID())
            return True
        return False
    
    def getAgentByID(self, agentID):
        for agent in self.agents:
            if agent.getID() == agentID:
                return agent
        return None
    
    def getState(self):
        state = {
            "width" : self.width,
            "height" : self.height,
            "tick" : self.tick,
            "world" : self.world,
            "rngState" : self.rng.getstate(),
            "actedAgents" : self.actedAgents,
            "agents" : [
                {
                    "agentID" : agent.agentID,
                    "position" : agent.position,
                    "energy" : agent.energy,
                    "hunger" : agent.hunger,
                    "alive" : agent.alive,
                    "personality" : agent.personality,
                    "visitedPositions" : agent.visitedPositions,
                    "positionHistory" : agent.positionHistory
                } 
            for agent in self.agents]
        }
        return copy.deepcopy(state)
    
    def clone(self):
        return copy.deepcopy(self)
    
    def predictFuture(self, ticks):
        if type(ticks) is not int:
            raise TypeError("Ticks must be an integer")
        if ticks < 0:
            raise ValueError("Ticks cannot be negative")
        c = self.clone()
        for _ in range(ticks):
            c.runAutonomousTick()
        return c
    
    def saveHistory(self):
        self.history.append(self.getState())
    
    def restoreState(self, state):
        self.width = state["width"]
        self.height = state["height"]
        self.rng.setstate(state["rngState"])
        self.tick = state["tick"]
        self.world = copy.deepcopy(state["world"])
        self.actedAgents = copy.deepcopy(state["actedAgents"])
        self.agents = []
        for agentState in state["agents"]:
            agent = Agent(
                agentID=agentState["agentID"],
                position=agentState["position"],
                energy=agentState["energy"],
                hunger=agentState["hunger"],
                alive=agentState["alive"],
                personality=agentState["personality"]
            )
            agent.visitedPositions = copy.deepcopy(
                agentState["visitedPositions"]
            )
            agent.positionHistory = copy.deepcopy(
                agentState["positionHistory"]
            )
            self.agents.append(agent)
    
    def rewind(self, targetTick):
        if type(targetTick) is not int:
            raise TypeError("Target tick must be an integer")
        if targetTick < 0:
            raise ValueError("Target tick cannnot be negative")
        for i in range(len(self.history) - 1, -1, -1):
            state = self.history[i]
            if state["tick"] == targetTick:
                self.restoreState(state)
                self.history = self.history[:i + 1]
                return
        raise ValueError("Requested tick not found in history")
        
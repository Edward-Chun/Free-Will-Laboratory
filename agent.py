from direction import Direction
from action import Action

class Agent:
    def __init__(
        self, 
        agentID, 
        position, 
        energy=100, 
        hunger=0, 
        alive=True,
        personality=None
        ):
        self.agentID = agentID
        self.position = position
        self.energy = energy
        self.hunger = hunger
        self.alive = alive
        self.visitedPositions = {self.position}
        self.positionHistory = [self.position]
        
        requiredTraits = ("curiosity", 
                            "caution", 
                            "hungerSensitivity", 
                            "generosity", 
                            "aggression"
                        )
        
        if personality is None:
            personality = {
                "curiosity": 100,
                "caution": 25,
                "hungerSensitivity": 50,
                "generosity": 50,
                "aggression": 20
            }
        
        if not isinstance(personality, dict):
            raise TypeError("Personality must be a dictionary")
        
        for trait in requiredTraits:
            value = personality.get(trait)
            
            if not isinstance(value, (int, float)):
                raise TypeError(f"{trait} must be numeric")
            
            if not 0 <= value <= 100:
                raise ValueError(f"{trait} must be between 0 and 100")
            
        self.personality = personality.copy()
    
    def getID(self):
        return self.agentID
    
    def getPosition(self):
        return self.position
    
    def getEnergy(self):
        return self.energy
    
    def getHunger(self):
        return self.hunger
    
    def isAlive(self):
        return self.alive
    
    def setPosition(self, position):
        self.position = position
    
    def getProposedPosition(self, direction):
        x, y = self.position
        dx, dy = direction.value
        return (x + dx, y + dy)
    
    def updateHunger(self, amount):
        self.hunger = max(0, min(100, self.hunger + amount))
    
    def updateEnergy(self, amount):
        self.energy = max(0, min(100, self.energy + amount))
        if self.energy == 0:
            self.setAlive(False)
    
    def setAlive(self, alive):
        self.alive = alive
    
    def applyMetabolism(self):
        if not self.isAlive():
            return
        self.updateHunger(2)
        self.updateEnergy(-1)
    
    def decideAction(self, universe):
        directions = [
            Direction.UP,
            Direction.RIGHT,
            Direction.DOWN,
            Direction.LEFT
        ]
        available = []
        hungerThreshold = 80 - 0.6 * self.personality.get("hungerSensitivity")
        energyThreshold = 10 + 0.4 * self.personality.get("caution")
        
        
        for direction in directions:
            adjacent = self.getProposedPosition(direction)
            if universe.isValidPosition(adjacent) and not universe.isOccupied(adjacent):
                available.append(direction)
        
        if self.getHunger() >= hungerThreshold:
            for direction in available:
                adjacent = self.getProposedPosition(direction)
                if universe.hasFood(adjacent):
                    return direction
        
        if self.getEnergy() <= energyThreshold:
            return Direction.WAIT
        
        if self.personality.get("curiosity") >= 50:
            for direction in available:
                adjacent = self.getProposedPosition(direction)
                if not adjacent in self.visitedPositions:
                    return direction
            if available:
                return available[0]
        return Direction.WAIT
    
    def rememberPosition(self):
        currentPosition = self.getPosition()
        self.visitedPositions.add(currentPosition)
        self.positionHistory.append(currentPosition)
    
    def decideSocialAction(self, universe):
        if not self.isAlive():
            return None
        neighbors = universe.getAdjacentAgents(self)
        for neighbor in neighbors:
            if (self.personality.get("generosity") >= 60
                and self.getEnergy() >= 60
                and neighbor.getEnergy() <= 40
                ):
                return (Action.SHARE, neighbor.getID())
        for neighbor in neighbors:
            if (self.personality.get("aggression") >= 70
                and self.getEnergy() <= 40
                and neighbor.getEnergy() >= 30
                ):
                return (Action.STEAL, neighbor.getID())
        return None
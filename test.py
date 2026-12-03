from universe import Universe
from agent import Agent

u = Universe(5, 5, seed=42)
u.addAgent(Agent(1, (2, 2)))
u.addFood(5)

u.saveHistory()

for _ in range(10):
    u.runAutonomousTick()

originalFuture = u.getState()

print("Before rewind:", u.tick)
print("History length:", len(u.history))

u.rewind(5)

print("After rewind:", u.tick)
print("History length:", len(u.history))

for _ in range(5):
    u.runAutonomousTick()

print("After replay:", u.tick)
print("Identical future:", u.getState() == originalFuture)
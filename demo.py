"""Presentation suite for the current Free Will simulation engine."""
from universe import Universe
from agent import Agent
from direction import Direction


def traits(**changes):
    return dict(Agent('template', (0, 0)).personality, **changes)


def show(u):
    print(f'\nTick {u.tick} | Living: {sum(a.isAlive() for a in u.agents)} | Food: {sum(row.count("F") for row in u.world)}')
    grid = [row.copy() for row in u.world]
    for a in u.agents:
        x, y = a.getPosition()
        grid[y][x] = str(a.getID()) if a.isAlive() else 'X'
    print('\n'.join(' '.join(f'{cell:>2}' for cell in row) for row in grid))
    print(f'{"Agent":<8}{"Position":<12}{"Energy":>8}{"Hunger":>8}{"Alive":>8}')
    for a in u.agents:
        print(f'{str(a.getID()):<8}{str(a.getPosition()):<12}{a.getEnergy():>8}{a.getHunger():>8}{str(a.isAlive()):>8}')


def pause(message='Press Enter to continue...'):
    input('\n' + message)


def advance(u, n):
    for _ in range(n):
        u.runAutonomousTick()


def makeWorld(curiosity=100):
    u = Universe(8, 6, seed=42)
    u.addAgent(Agent('A', (2, 2), energy=90, personality=traits(curiosity=curiosity, generosity=90)))
    u.addAgent(Agent('B', (3, 2), energy=30, personality=traits(aggression=90)))
    u.addAgent(Agent('C', (6, 4), hunger=70))
    u.addFood(10)
    u.saveHistory()
    return u


def basic():
    u = Universe(6, 5, seed=42)
    a = Agent('A', (2, 2))
    u.addAgent(a); u.addFood(5); show(u)
    pause('Enter to move right and advance time: ')
    print('Move accepted:', u.moveAgent(a, Direction.RIGHT))
    print('Second move in same tick accepted:', u.moveAgent(a, Direction.DOWN))
    u.step(); show(u)


def survival():
    u = Universe(5, 5, seed=42)
    a = Agent('A', (2, 2), energy=10, hunger=70)
    u.addAgent(a); u.world[1][2] = 'F'; show(u)
    pause('Enter to eat: ')
    u.moveAgent(a, Direction.UP); u.step(); show(u)
    pause('Enter to advance without food: ')
    for _ in range(100):
        if not a.isAlive(): break
        u.step()
        print(f'Tick {u.tick}: energy={a.getEnergy()}, hunger={a.getHunger()}, alive={a.isAlive()}')


def interactive(u, limit=10):
    show(u)
    for _ in range(limit):
        if input('Enter for next tick, q to stop: ').strip().lower() == 'q': break
        u.runAutonomousTick(); show(u)


def autonomy():
    u = Universe(8, 6, seed=42)
    for a in [Agent('A',(2,2)), Agent('B',(5,3),hunger=70), Agent('C',(4,4),energy=15)]: u.addAgent(a)
    u.addFood(12); u.saveHistory(); interactive(u)


def personality():
    for name, changes in [('Curious',dict(curiosity=100)), ('Passive',dict(curiosity=10)), ('Cautious',dict(caution=100))]:
        u = Universe(5,5,seed=42)
        a = Agent('A',(2,2),energy=40,hunger=20,personality=traits(**changes)); u.addAgent(a)
        print(name, a.personality, 'Decision:', a.decideAction(u).name)
        u.runAutonomousTick(); show(u)
        pause()


def memory():
    u = Universe(5,5); a = Agent('A',(2,2)); u.addAgent(a)
    print('Initial decision:', a.decideAction(u).name)
    pause('Enter to visit the upper cell and return: ')
    for d in (Direction.UP, Direction.DOWN): u.moveAgent(a,d); u.step()
    print('Memory:', a.positionHistory, '\nNew decision:', a.decideAction(u).name)
    u.runAutonomousTick(); show(u)


def determinism():
    a,b = makeWorld(),makeWorld()
    print('Initial states match:', a.getState()==b.getState())
    for _ in range(10):
        if input('Enter to advance both, q to stop: ').lower()=='q': break
        advance(a,1); advance(b,1); show(a); show(b)
        print('States match:', a.getState()==b.getState())


def divergence():
    worlds=[]
    for c in (50,49):
        u=Universe(5,5,seed=42); u.addAgent(Agent('A',(2,2),personality=traits(curiosity=c))); u.saveHistory(); worlds.append(u)
    for _ in range(5):
        if input('Enter to advance both, q to stop: ').lower()=='q': break
        for c,u in zip((50,49),worlds):
            advance(u,1); print('Curiosity:',c); show(u)
    print('A threshold difference, not proof of mathematical chaos.')


def social(steal=False):
    u=Universe(5,5,seed=42)
    a=Agent('A',(2,2),energy=30 if steal else 90,personality=traits(aggression=90 if steal else 20,generosity=20 if steal else 90))
    b=Agent('B',(3,2),energy=90 if steal else 30,personality=traits(curiosity=0))
    u.addAgent(a); u.addAgent(b); u.saveHistory(); show(u)
    print('Social decision:', a.decideSocialAction(u))
    pause('Enter to execute the autonomous tick: ')
    advance(u,1); show(u)
    print('Energy transfer: 10; normal metabolism also applies.')


def laplace():
    u=makeWorld(); initial=u.getState(); show(u)
    pause('Enter to predict 5 ticks into the future: ')
    predicted=u.predictFuture(5); show(predicted)
    print('Original unchanged:', u.getState()==initial)
    pause('Enter to let the real universe advance 5 ticks: ')
    advance(u,5); show(u)
    print('Prediction matches reality:', predicted.getState()==u.getState())


def rewind(branch=False):
    u=makeWorld(); advance(u,10); original=u.getState(); show(u)
    pause('Enter to rewind to tick 0: ')
    u.rewind(0); show(u)
    if branch:
        a=u.getAgentByID('A'); a.personality['generosity']=0; a.personality['curiosity']=0
        u.history.pop(); u.saveHistory()
        print('Changed A generosity and curiosity to 0 at tick 0.')
    pause('Enter to replay 10 ticks: ')
    advance(u,10); show(u)
    print('Original future matches replay:', original==u.getState())
    print('Original final agents:', [(a['agentID'],a['position'],a['energy']) for a in original['agents']])


def full():
    interactive(makeWorld(),30)


def main():
    demos=[('Basic Universe',basic),('Survival and Metabolism',survival),('Autonomous Agents',autonomy),('Personality',personality),('Memory and Experience',memory),('Determinism',determinism),('Causal Divergence',divergence),('Cooperation',social),('Self-Interest',lambda:social(True)),("Laplace's Demon",laplace),('Rewind and Replay',rewind),('Alternate Timeline',lambda:rewind(True)),('Full Simulation',full)]
    while True:
        print('\n'+'='*55+'\nFREE WILL | PRE-GUI SIMULATION DEMONSTRATION\n'+'='*55)
        for i,(name,_) in enumerate(demos,1): print(f'[{i:2}] {name}')
        print('[ 0] Exit')
        choice=input('Select demonstration: ').strip()
        if choice=='0': return
        if not choice.isdigit() or not 1<=int(choice)<=len(demos): print('Invalid selection.'); continue
        name,fn=demos[int(choice)-1]; print('\n=== '+name.upper()+' ==='); fn(); pause('Enter to return to menu: ')


if __name__=='__main__':
    try: main()
    except (KeyboardInterrupt, EOFError): print('\nDemonstration ended.')

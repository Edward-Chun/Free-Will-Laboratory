"""Controlled free-will experiments using the original simulation engine."""
import random
from agent import Agent
from universe import Universe
from direction import Direction


def scenario(kind='choice'):
    u = Universe(5, 5, seed=42)
    a = Agent(1, (2, 2), energy=80)
    if kind == 'share':
        a.personality['generosity'] = 90
        u.addAgent(a)
        u.addAgent(Agent(2, (3, 2), energy=30))
    elif kind == 'steal':
        a.energy = 30
        a.personality['aggression'] = 90
        u.addAgent(a)
        u.addAgent(Agent(2, (3, 2), energy=80))
    else:
        u.addAgent(a)
    u.saveHistory()
    return u


def available(u, a):
    return [d for d in Direction if d == Direction.WAIT or (
        u.isValidPosition(a.getProposedPosition(d)) and
        not u.isOccupied(a.getProposedPosition(d)))]


def intention(u, a):
    social = a.decideSocialAction(u)
    if social:
        return f'{social[0].name} with agent {social[1]}'
    return a.decideAction(u).name


def override(u, direction):
    """External intervention on agent 1; other agents still act normally."""
    a = u.getAgentByID(1)
    if not u.moveAgent(a, direction):
        raise ValueError('Action is not available')
    u.runAutonomousTick()
    return u


def choose(u):
    options = available(u, u.getAgentByID(1))
    for i, d in enumerate(options, 1):
        print(f'  {i}. {d.name}')
    while True:
        try:
            n = int(input('Choose an action: '))
            if 1 <= n <= len(options):
                return options[n-1]
        except ValueError:
            pass
        print('Choose a listed number.')


def compare(a, b):
    print(f'\nComplete states identical: {a.getState() == b.getState()}')
    for x, y in zip(a.agents, b.agents):
        print(f'Agent {x.getID()}: position {x.position} vs {y.position}; energy {x.energy} vs {y.energy}')


def reflect(question):
    print('\nDISCUSS:', question)
    answer = input('Your view (Enter to skip): ').strip()
    if answer:
        print('Consider what would count as evidence against your view.')


def determinism(show, animate):
    u = scenario()
    print('\nDETERMINISM | Does the past fix the future?')
    show(u)
    n = int(input('Predict how many ticks [1-30]? ') or '5')
    if not 1 <= n <= 30:
        raise ValueError('Choose 1-30 ticks')
    before = u.getState()
    prediction = u.predictFuture(n)
    print('Prediction left the universe unchanged:', before == u.getState())
    print('Predicted future:'); show(prediction)
    input('Enter to run the actual universe...')
    animate(u, n)
    actual = u.getState()
    print('Prediction correct:', actual == prediction.getState())
    input('Enter to rewind and replay...')
    u.rewind(0)
    print('Original state restored:', before == u.getState())
    for _ in range(n): u.runAutonomousTick()
    print('Replay identical:', actual == u.getState())
    reflect('Does an inevitable decision necessarily lack freedom? Hard determinists say yes; compatibilists disagree.')


def indeterminism(show):
    u = scenario()
    print('\nINDETERMINISM | Is chance freedom?')
    show(u)
    a = u.getAgentByID(1)
    print('Autonomous intention:', intention(u, a))
    print('Ten trials from the same stored state:')
    rng = random.SystemRandom()
    for i in range(10):
        trial = u.clone()
        d = rng.choice(available(trial, trial.getAgentByID(1)))
        override(trial, d)
        print(f'  Trial {i+1:2}: {d.name:5} -> {trial.agents[0].position}')
    print('External randomness is not captured by the snapshot. This models unpredictability, not proof of metaphysical indeterminism.')
    reflect('If chance rather than your reasons determines your action, are you more free?')


def libertarian(show):
    u = scenario()
    print('\nLIBERTARIAN FREE WILL | Could you have done otherwise?')
    show(u)
    predicted = u.predictFuture(1)
    print('Demon predicts:', intention(u, u.agents[0]))
    d = choose(u)
    override(u, d)
    show(u)
    compare(predicted, u)
    print('Your input is an additional cause. An override is not evidence that the agent itself has libertarian freedom.')
    reflect('What would distinguish a genuinely self-authored alternative from chance or external control?')


def compatibilism(show):
    u = scenario('share')
    print('\nCOMPATIBILISM | Acting on your own motivations')
    show(u)
    print('Agent 1 has generosity 90 and intends to', intention(u, u.agents[0]))
    autonomous = u.predictFuture(1)
    print('\nAutonomous outcome:'); show(autonomous)
    input('Enter to force the same agent to move away instead...')
    override(u, Direction.LEFT)
    print('Externally constrained outcome:'); show(u)
    compare(autonomous, u)
    print('Both outcomes can have causes. Only the first follows the modeled intention of agent 1.')
    reflect('Is freedom acting on your own reasons without coercion, even if those reasons have causes?')


def responsibility(show):
    u = scenario('steal')
    print('\nMORAL RESPONSIBILITY | Who is responsible for a harmful choice?')
    show(u)
    print('Agent 1 has aggression 90 and intends to', intention(u, u.agents[0]))
    original = u.predictFuture(1)
    print('Original outcome:'); show(original)
    score = int(input('Change aggression (0-100) [20]: ') or '20')
    if not 0 <= score <= 100: raise ValueError('Choose 0-100')
    u.agents[0].personality['aggression'] = score
    u.history[-1] = u.getState()
    print('New intention:', intention(u, u.agents[0]))
    u.runAutonomousTick()
    show(u); compare(original, u)
    print('The agent did not choose its assigned traits. Changing a trait changes the causal conditions.')
    reflect('Should we blame the agent, its designer, or focus on preventing future harm?')


def skepticism(show):
    u = scenario()
    print('\nHARD INCOMPATIBILISM | Is either causation or chance enough?')
    show(u)
    print('Rule-based action:', intention(u, u.agents[0]))
    print('Chance-based action:', random.SystemRandom().choice(available(u, u.agents[0])).name)
    print('Externally selected action:', choose(u).name)
    print('Hard incompatibilists question whether any of these mechanisms supplies the control required for basic-desert moral responsibility.')
    reflect('What kind of control would justify praise or blame simply because someone deserves it?')

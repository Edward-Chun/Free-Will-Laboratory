"""Free Will Laboratory: run with python3 presentation.py."""
import experiments as e
import sandbox


def main():
    while True:
        print('\n' + '='*58)
        print('FREE WILL LABORATORY | What does it mean to choose?')
        print('='*58)
        print('1. Determinism & Laplace\'s demon')
        print('2. Indeterminism & chance')
        print('3. Libertarian free will & alternative possibilities')
        print('4. Compatibilism & coercion')
        print('5. Moral responsibility & personality')
        print('6. Hard incompatibilism & skepticism')
        print('7. Original interactive universe sandbox')
        print('0. Exit')
        try:
            choice = input('Experiment: ').strip()
            if choice == '0': return
            if choice == '1': e.determinism(sandbox.show, sandbox.run_ticks)
            elif choice == '2': e.indeterminism(sandbox.show)
            elif choice == '3': e.libertarian(sandbox.show)
            elif choice == '4': e.compatibilism(sandbox.show)
            elif choice == '5': e.responsibility(sandbox.show)
            elif choice == '6': e.skepticism(sandbox.show)
            elif choice == '7': sandbox.main()
            else: print('Choose a listed experiment.')
        except ValueError as exc:
            print('Invalid input:', exc)
        except (EOFError, KeyboardInterrupt):
            print('\nLeaving laboratory.')
            return

if __name__ == '__main__': main()

from pathlib import Path
import sys

PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from market.Market import Market


def main(*param):
    print(f"main: param {len(param)}")
    market = Market()
    market.main()
    sys.exit(0)

def is_market_ok():
    Market().checkStartOk()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1]
        func = globals().get(command)
        if not callable(func):
            raise SystemExit(f"Unknown function: {command}()")
        func(*sys.argv[2:])
    else:
        main()

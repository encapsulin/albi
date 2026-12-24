

def main(*param):
    print(f"main: param {len(param)}")
    pass


import sys
if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1]
        func = globals().get(command)
        if not callable(func):
            raise SystemExit(f"Unknown function: {command}()")
        func(*sys.argv[2:])
    else:
        main()

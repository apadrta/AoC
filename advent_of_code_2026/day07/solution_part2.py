
#!/usr/bin/env python3

from z3 import *
import re
import sys

# --------------------------------------------------
# Configuration
# --------------------------------------------------

INPUT_FILE = "input.txt"
TARGET = "X"

# --------------------------------------------------
# Initialize solver
# --------------------------------------------------

slv = Solver()

variables = {}
counter = 0


def get_location(name):
    """Get or create a 2D location."""
    if name not in variables:
        variables[name] = [
            Real(f'{name}_x'),
            Real(f'{name}_y')
        ]
    return variables[name]


def add_constraint(equation):
    """Add a tracked constraint."""
    global counter

    slv.assert_and_track(
        equation,
        Bool(f'equation_{counter}')
    )
    counter += 1


# --------------------------------------------------
# Parse instructions
# --------------------------------------------------

def add_equation(line):

    # A is at 10,20
    match = re.match(
        r'^(\w+)\s+is\s+at\s+(-?\d+),\s*(-?\d+)$',
        line
    )

    if match:
        name, x, y = match.groups()

        vx, vy = get_location(name)

        add_constraint(vx == int(x))
        add_constraint(vy == int(y))
        return

    # B is +17,-161 from A
    match = re.match(
        r'^(\w+)\s+is\s+([+-]?\d+),\s*([+-]?\d+)\s+from\s+(\w+)$',
        line
    )

    if match:
        name, dx, dy, origin = match.groups()

        ax, ay = get_location(origin)
        bx, by = get_location(name)

        add_constraint(bx == ax + int(dx))
        add_constraint(by == ay + int(dy))
        return

    # C is between A and B
    match = re.match(
        r'^(\w+)\s+is\s+between\s+(\w+)\s+and\s+(\w+)$',
        line
    )

    if match:
        name, first, second = match.groups()

        ax, ay = get_location(first)
        bx, by = get_location(second)
        cx, cy = get_location(name)

        add_constraint(cx == (ax + bx) / 2)
        add_constraint(cy == (ay + by) / 2)
        return

    raise ValueError(f"Unknown instruction: {line}")


# --------------------------------------------------
# Load input
# --------------------------------------------------

with open(INPUT_FILE) as f:
    for line in f:
        line = line.strip()

        if line:
            add_equation(line)


# Make sure target exists
tx, ty = get_location(TARGET)


# --------------------------------------------------
# Solve
# --------------------------------------------------

print(f"Loaded {counter} constraints")
print(f"Loaded {len(variables)} locations")

result = slv.check()

print("Solver check:", result)


if result == sat:

    model = slv.model()

    x = model.eval(tx)
    y = model.eval(ty)

    print("\nSolution:")
    print(f"{TARGET} = ({x}, {y})")

    # Check uniqueness of target coordinates
    slv.push()

    slv.add(Or(tx != x, ty != y))

    alternative = slv.check()

    slv.pop()

    if alternative == unsat:
        print("Target coordinates are UNIQUE.")
    elif alternative == sat:
        print("WARNING: Multiple solutions exist!")
    else:
        print("Uniqueness check: UNKNOWN")

elif result == unsat:

    print("\nConflicting equations:")

    for equation in slv.unsat_core():
        print(" ", equation)

elif result == unknown:

    print("Z3 could not determine a solution.")
    print("Reason:", slv.reason_unknown())

#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Advent of Code solution
"""

import argparse
from copy import deepcopy
import numpy as np
import z3


def get_args():
    """
    Cmd line argument parsing (preprocessing)
    """
    # Assign description to the help doc
    parser = argparse.ArgumentParser(
        description='Advent of code 2026 day 7')

    # Add arguments
    parser.add_argument(
        '-i',
        '--infile',
        type=str,
        help='Input filename',
        required=True)

    # Array for all arguments passed to script
    args = parser.parse_args()

    # Return arg variables
    return args.infile


def read_data(filename):
    """
    read input data
    """
    data = []
    with open(filename, "r", encoding="utf8") as fhnd:
        data = fhnd.readlines()
    data = [x.strip() for x in data]
   
    out = {}
    for item in data:
        key, other = item.split(' ', 1)
        if "is at" in other:
            value = [int(x) for x in other[6:].split(',')]
            out[key] = ['n', value]  # n = number
        elif "is between" in other:
            value = other[11:].split(' and ')
            out[key] = ['b', value]  # b = between
        else:
            other = other.split(' ')
            out[key] = ['r', other[-1], [int(x) for x in other[1].split(',')]]  # r = relative
    return out


def read_data_multi(filename):
    """
    read input data
    """
    data = []
    with open(filename, "r", encoding="utf8") as fhnd:
        data = fhnd.readlines()
    data = [x.strip() for x in data]
   
    out = {}
    for item in data:
        key, other = item.split(' ', 1)
        if key not in out:
            out[key] = []
        if "is at" in other:
            value = [int(x) for x in other[6:].split(',')]
            out[key].append(['n', value])  # n = number
        elif "is between" in other:
            value = other[11:].split(' and ')
            out[key].append(['b', value])  # b = between
        else:
            other = other.split(' ')
            out[key].append(['r', other[-1], [int(x) for x in other[1].split(',')]])  # r = relative
    return out


def solve_equation(data, target):
    """
    solve by z3 solver
    """
#    print(data)

    # define variables
    dim = 2
    variables = {}
    varidx = 0
    for key, values in data.items():
        if key not in variables:
            variables[key] = z3.IntVector(f'var{varidx}', dim)
            varidx += 1
        for value in values:
            if value[0] == 'r':
                if value[1] not in variables:
                    variables[value[1]] = z3.IntVector(f'var{varidx}', dim)
                    varidx += 1
            if value[0] == 'b':
                if value[1][0] not in variables:
                    variables[value[1][0]] = z3.IntVector(f'var{varidx}', dim)
                    varidx += 1
                if value[1][1] not in variables:
                    variables[value[1][1]] = z3.IntVector(f'var{varidx}', dim)
                    varidx += 1

    # create solver
    slv = z3.Solver()

    # define equations
    for key, values in data.items():
        for value in values:
            if value[0] == 'n':
                for idx in range(0, dim):
                    slv.add(variables[key][idx] == value[1][idx])
            elif value[0] == 'r':
                for idx in range(0, dim):
                    slv.add(variables[key][idx] == variables[value[1]][idx] + value[2][idx])
            elif value[0] == 'b':
                for idx in range(0, dim):
                    slv.add(variables[value[1][0]][idx] == 2 * variables[key][idx] - variables[value[1][1]][idx])

    print(f'Solver check: {slv.check()}')

    if slv.check() == z3.sat:
        model = slv.model()
        return [model.eval(v) for v in variables[target]]


def main():
    """
    main
    """

    filename = get_args()
    data = read_data(filename)

    # part 1
    data = read_data_multi(filename)
    ret = solve_equation(data, 'SHOVEL')
    print(f"Solution part1: {ret[0]},{ret[1]}")

    # part 2
    data = read_data_multi(filename)
    ret = solve_equation(data, 'X')
    print(f"Solution part2: {ret[0]},{ret[1]}")


if __name__ == '__main__':
    main()

# EOF

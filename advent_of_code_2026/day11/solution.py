#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Advent of Code solution
"""

import argparse


def get_args():
    """
    Cmd line argument parsing (preprocessing)
    """
    # Assign description to the help doc
    parser = argparse.ArgumentParser(
        description='Advent of code 2026 day 11')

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

    instructions = []

    for item in data:
        wrk = item.split(' if ')
        cond = None
        if len(wrk) == 2:
            cond = wrk[1].split(' ')[1:]
            cond[1] = int(cond[1])
        wrk = wrk[0].split(' = ')[-1]
        wrk = wrk.split(' ')
        inst = []
        if wrk[0] == 'acc':
            inst = [+1, int(wrk[2])]
        else:
            inst = [-1, int(wrk[0])]
        instructions.append({'cond': cond, 'inst': inst})

    return instructions


def run_program(data, init):
    """
    run program
    """
    acc = init
    for item in data:
        # skip instruction if condition not fulfilled
        if item['cond']:
            if item['cond'][0] == '<' and (acc >= item['cond'][1]):
                continue
            if item['cond'][0] == '>' and (acc <= item['cond'][1]):
                continue
        # perform instruction
        acc = acc * item['inst'][0] + item['inst'][1]

    return acc


def clip(intervals, condition, threshold):
    """
    Restrict intervals according to the condition.
    """
    result = []

    for low, high in intervals:
        if condition == "<":
            high = min(high, threshold - 1)
        elif condition == ">":
            low = max(low, threshold + 1)
        elif condition == ">=":
            low = max(low, threshold)
        elif condition == "<=":
            high = min(high, threshold)

        if low <= high:
            result.append((low, high))

    return result


def normalize(intervals):
    """
    Merge overlapping/adjacent intervals.
    """
    intervals.sort()
    result = []

    for low, high in intervals:
        if result and low <= result[-1][1] + 1:
            result[-1] = (result[-1][0], max(result[-1][1], high))
        else:
            result.append((low, high))

    return result


INV_CONDITION = {
    '>': '<=',
    '<': '>=',
}


def reverse_step(intervals, item):
    """
    perform one operation and move intervals
    """
    results = []
    if item['cond']:
        # condition
        if item['inst'][0] == 1:
            true_int = []
            for low, high in intervals:
                true_int.append((low - item['inst'][1], high - item['inst'][1]))
        else:
            true_int = []
            for low, high in intervals:
                true_int.append((item['inst'][1] - high, item['inst'][1] - low))

        results = clip(true_int, item['cond'][0], item['cond'][1])
        results += clip(intervals, INV_CONDITION[item['cond'][0]], item['cond'][1])

    else:
        # no condition -> just move borders of interval
        if item['inst'][0] == 1:
            results = []
            for low, high in intervals:
                results.append((low - item['inst'][1], high - item['inst'][1]))
        else:
            results = []
            for low, high in intervals:
                results.append((item['inst'][1] - high, item['inst'][1] - low))

    return normalize(results)


def find_inputs(data, target):
    """
    find possible inputs for output == target
    """
    intervals = [(target, target)]

    for item in reversed(data):
        intervals = reverse_step(intervals, item)

    return intervals


def main():
    """
    main
    """

    filename = get_args()
    data = read_data(filename)

    # part 1
    ret = run_program(data, 2026)
    print(f"Solution part1: {ret}")

    # part 2
    ints = find_inputs(data, 2026)
    sums = 0
    for item in ints:
        sums += item[1] - item[0] + 1
    print(f"Solution part2: {sums}")


if __name__ == '__main__':
    main()

# EOF

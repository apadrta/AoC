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
        description='Advent of code 2026 day 2')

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

    return data[0]


def get_dist(pattern, program):
    """
    count the distance
    """
    # prepare
    pat_len = len(pattern)
    pat_pos = {}
    for idx, item in enumerate(pattern):
        pat_pos[item] = idx
    # compute
    dist = 0
    pos = pattern[0]
    for item in program:
        step = pat_len
        if pos != item:
            step = (pat_pos[item] - pat_pos[pos] + pat_len) % pat_len
        dist += step
#        print(f"{pos} -> {item}, step={step}, dist={dist}")
        pos = item
    return dist


def get_dist_rearranged(pattern, program):
    """
    count the distance in rearranged program
    """
    # prepare
    pat_len = len(pattern)
    pat_pos = {}
    for idx, item in enumerate(pattern):
        pat_pos[item] = idx
    ins_occ = {}
    for item in program:
        if item not in ins_occ:
            ins_occ[item] = 0
        ins_occ[item] += 1
    besties = {}
    for item in pattern:
        besties[item] = []
        for pos in pattern:
            step = pat_len
            if pos != item:
                step = (pat_pos[pos] - pat_pos[item] + pat_len) % pat_len
            besties[item].append([pos, step])
        besties[item] = sorted(besties[item], key=lambda item: item[1], reverse=True)

    # process
    act = 'r'
    available = list(ins_occ.keys())
    dist = 0
    while available:
        available.remove(act)
        # moving on the same waypoints
        dist += pat_len * ins_occ[act]
        # pick best next waypoint
        next_pos = None
        for item in besties[act]:
            if item[0] in available:
                next_pos = item
                break
        if not next_pos:
            break
        # moving on the most distant waypoint (consume that instruction)
        dist += next_pos[1]
        act = next_pos[0]
        ins_occ[act] -= 1

    return dist


def main():
    """
    main
    """

    filename = get_args()
    data = read_data(filename)

    # part 1
    ret = get_dist('roygbv', data)
    print(f"Solution part1: {ret}")

    # part 2
    ret = get_dist_rearranged('roygbv', data)
    print(f"Solution part2: {ret}")


if __name__ == '__main__':
    main()

# EOF

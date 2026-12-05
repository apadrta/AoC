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
        description='Advent of code 2026 day 5')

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

    insts = data[0].split('] [')
    insts[0] = insts[0][1:]
    insts[-1] = insts[-1][:-1]
    out = []
    for inst in insts:
        if inst == 'oct':
            out.append(['o'])
        elif inst == 'bksp':
            out.append(['b'])
        elif inst[0] == '*':
            out.append(['*', int(inst[1:])])
        elif inst[0] == '/':
            out.append(['/', int(inst[1:])])
        elif '>' in inst:
            nums = inst.split('->')
            out.append(['>', nums[0], nums[1]])
        else:
            out.append(['=', inst])
    return out


def get_possible_nums(instructions, maxpush):
    """
    get list of possible numbers
    """
    alls = [0]
    possible = [0]
    pushed = 0
    prev_size = 1
    while True:
        print(f"{pushed} buttons pushed ({len(alls)} numbers)")
        new = []
        for curr in possible:
            for inst in instructions:
                if inst[0] == 'o':
                    res = int(f"{curr:o}")
                elif inst[0] == 'b':
                    res = 0
                    if curr > 9:
                        res = int(str(curr)[:-1])
                elif inst[0] == '*':
                    res = curr * inst[1]
                elif inst[0] == '/':
                    res = curr // inst[1]
                elif inst[0] == '>':
                    res = int(str(curr).replace(inst[1], inst[2]))
                else:  # inst[0] == '='
                    res = int(str(curr) + inst[1])
                if res > 9999:
                    res = curr
                if res not in new:
                    new.append(res)
        possible = new
        alls = list(set(alls + possible))
        pushed += 1
        if maxpush > 0 and pushed == maxpush:
            break
        if maxpush == 0 and len(alls) == prev_size:
            break
        prev_size = len(alls)
    return alls


def main():
    """
    main
    """

    filename = get_args()
    data = read_data(filename)

    # part 1
    ret = get_possible_nums(data, 3)
    sums = 0
    for item in ret:
        sums += item
    print(f"Solution part1: {sums}")

    # part 2
    ret = get_possible_nums(data, 0)
    sums = 0
    for item in ret:
        sums += item
    print(f"Solution part2: {sums}")


if __name__ == '__main__':
    main()

# EOF

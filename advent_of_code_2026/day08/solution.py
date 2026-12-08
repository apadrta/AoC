#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Advent of Code solution
"""

import argparse
from math import isqrt


def get_args():
    """
    Cmd line argument parsing (preprocessing)
    """
    # Assign description to the help doc
    parser = argparse.ArgumentParser(
        description='Advent of code 2026 day 8')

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
        if 'Seed:' in item:
            out['seed'] = item[6:]
        elif 'Password start:' in item:
            out['start'] = int(item[16:])
        elif 'Password length:' in item:
            out['len'] = int(item[17:])

    return out


def get_passwd(data):
    """
    generate password
    """
    string = data['seed']
    idx = 0
    while len(string) < data['start'] + data['len']:
        app = string[idx:2*idx+1]
        string = string + app[::-1]
        idx += 1
    return string[data['start'] - 1:data['start'] + data['len'] - 1]


def get_char(seed, pos):
    """
    Return character at given pos.
    """
    seedlen = len(seed)

    while pos > seedlen:
        # quadratic equation solve
        num = (isqrt(1 + 8 * (pos - seedlen)) - 1) // 2
        if seedlen + num * (num + 1) // 2 < pos:
            num += 1

        # previous step
        prev_len = seedlen + num * (num-1) // 2

        # map position
        pos = 2*num - (pos - prev_len)

    return seed[pos - 1]


def get_passwd_opt(data):
    """
    generate password
    """
    out = ''
    for idx in range(data['start'], data['start'] + data['len']):
        out += get_char(data['seed'], idx)

    return out


def main():
    """
    main
    """

    filename = get_args()
    data = read_data(filename)
    # part 1
    ret = get_passwd(data)
    print(f"Solution part1: {ret}")

    # part 2
    data['start'] = data['start'] + 100000000000000
    ret = get_passwd_opt(data)
    print(f"Solution part2: {ret}")


if __name__ == '__main__':
    main()

# EOF

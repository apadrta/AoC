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
        description='Advent of code 2026 day 3')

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

    trees = {}
    for idx, line in enumerate(data):
        for jdx, item in enumerate(line):
            if item == '#':
                if idx not in trees:
                    trees[idx] = []
                trees[idx].append(jdx)
    return trees


def count_squares(data):
    """
    count number of squares in data
    """
    nums = 0
    for row in data:
        for jdx, _ in enumerate(data[row]):
            for candidate in data[row][jdx+1:]:
                size = candidate - data[row][jdx]
                if row + size not in data:
                    continue
                if data[row][jdx] in data[row+size] and data[row][jdx] + size in data[row+size]:
                    nums += 1
                else:
                    continue
    return nums


def count_any_squares(data):
    """
    count number of squares in data in any rotation
    """
    nums = 0
    for row in data:
        for jdx, _ in enumerate(data[row]):
            left_upper = [row, data[row][jdx]]

            candidates = []
            for key, value in data.items():
                for item in value:
                    if key >= left_upper[0] and item > left_upper[1]:
                        candidates.append([key, item])

            for candidate in candidates:
                size = [candidate[0] - left_upper[0], candidate[1] - left_upper[1]]
                if candidate[0] + size[1] not in data or candidate[1] - size[0] not in data[candidate[0] + size[1]]:
                    continue
                if left_upper[0] + size[1] not in data or left_upper[1] - size[0] not in data[left_upper[0] + size[1]]:
                    continue
                nums += 1
    return nums


def main():
    """
    main
    """

    filename = get_args()
    data = read_data(filename)

    # part 1
    ret = count_squares(data)
    print(f"Solution part1: {ret}")

    # part 2
    ret = count_any_squares(data)
    print(f"Solution part2: {ret}")


if __name__ == '__main__':
    main()

# EOF

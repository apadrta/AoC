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
        description='Advent of code 2026 day 1')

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
    data = [int(x.strip()) for x in data]

    return data


def multiply_three(mydict, first):
    """
    perform sorted multiplying
    """
    nums = dict(sorted(mydict.items(), key=lambda item: item[1], reverse=first))
    muls = 1
    idx = 0
    for key in nums.keys():
        muls = muls * key
        idx += 1
        if idx == 3:
            break
    return muls


def main():
    """
    main
    """

    filename = get_args()
    data = read_data(filename)

    # common part
    nums = {}
    for item in data:
        if item not in nums:
            nums[item] = 0
        nums[item] += 1

    # part 1
    ret = multiply_three(nums, True)
    print(f"Solution part1: {ret}")

    # part 2
    ret = multiply_three(nums, False)
    print(f"Solution part2: {ret}")


if __name__ == '__main__':
    main()

# EOF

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
        description='Advent of code 2026 day 4')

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

    return data


def get_min_instruction(code):
    """
    git minimal number of instruction for barcode
    """
    num = 0
    while True:
        # hypothesis instruction length
        num += 1
        # check it
        valid = True
        for idx in range(0, num):
            arr = code[idx::num]
            corr = '?'
            isok = True
            for item in arr:
                if item == '?':
                    continue
                if corr == '?':
                    corr = item
                    continue
                if corr == item:
                    continue
                isok = False
                break
            if not isok:
                valid = False
                break
        if valid:
            return num
        if num == len(code):
            return num

    return num


def main():
    """
    main
    """

    filename = get_args()
    data = read_data(filename)

    # part 1
    sums = 0
    for barcode in data:
        ret = get_min_instruction(barcode)
        sums += ret
    print(f"Solution part1: {sums}")

    # part 2
    barcode = "".join(data)
    ret = get_min_instruction(barcode)
    print(f"Solution part2: {ret}")


if __name__ == '__main__':
    main()

# EOF

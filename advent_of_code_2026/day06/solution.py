#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Advent of Code solution
"""

import argparse
from math import sqrt
import numpy as np


def get_args():
    """
    Cmd line argument parsing (preprocessing)
    """
    # Assign description to the help doc
    parser = argparse.ArgumentParser(
        description='Advent of code 2026 day 6')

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
        froms, tmp = item.split('-')
        tos = tmp.split(',')
        if int(froms) not in out:
            out[int(froms)] = []
        for val in tos:
            if int(val) not in out:
                out[int(val)] = []
            out[int(froms)].append(int(val))
            out[int(val)].append(int(froms))
    return out


def place_nodes(data):
    """
    place nodes into matrix
    """
    # basic stats
    n_nodes = len(data)
    size = int(sqrt(n_nodes))
    corners = []
    borders = []
    insides = []
    for key, value in data.items():
        if len(value) == 2:
            corners.append(key)
        elif len(value) == 3:
            borders.append(key)
        elif len(value) == 4:
            insides.append(key)
        else:
            print('Bad node')

    # initiate
    arr = np.full((size, size), -1)
    init_corner = 0
    arr[(0, 0)] = corners[init_corner]  # top left corner - the choice affect the rotation
    corners.pop(init_corner)
    item = -1
    for item in borders:
        if arr[(0, 0)] in data[item]:
            arr[(0, 1)] = item  # second on first line - the chice affect the flipping
            break
    borders.remove(item)

    # create first line
    idx = 2
    while idx < size - 1:
        for item in borders:
            if arr[(0, idx - 1)] in data[item]:
                arr[0, idx] = item
                break
        borders.remove(item)
        idx += 1
    item = -1
    for item in corners:
        if arr[(0, size-2)] in data[item]:
            arr[(0, size-1)] = item
            break
    corners.remove(item)

    # create inside lines
    jdx = 1
    while jdx < size - 1:
        idx = 0
        while idx < size:
            if idx in [0, size - 1]:
                for item in borders:
                    if arr[(jdx-1, idx)] in data[item]:
                        arr[jdx, idx] = item
                        break
                borders.remove(item)
            else:
                for item in insides:
                    if arr[(jdx-1, idx)] in data[item]:
                        arr[jdx, idx] = item
                        break
                insides.remove(item)
            idx += 1
        jdx += 1

    # create last line
    idx = 0
    while idx < size:
        if idx in [0, size - 1]:
            for item in corners:
                if arr[(size-2, idx)] in data[item]:
                    arr[size-1, idx] = item
                    break
            corners.remove(item)
        else:
            for item in borders:
                if arr[(size-2, idx)] in data[item]:
                    arr[size-1, idx] = item
                    break
            borders.remove(item)
        idx += 1

    return arr, size


def get_position(arr, size):
    """
    get location
    """
    # correct values
    cor = [[47, 30], [29, 59], [56, 35]]

    for _ in range(0, 4):
        arr = np.rot90(arr)
        for _ in range(0, 2):
            arr = np.flip(arr, axis=1)
            for _ in range(0, 2):
                arr = np.flip(arr, axis=0)
                id1 = None
                id2 = None
                id3 = None
                id2026 = [2026, 2026]
                for jdx in range(0, size):
                    for idx in range(0, size):
                        if arr[jdx, idx] == 1:
                            id1 = [jdx, idx]
                        elif arr[jdx, idx] == 2:
                            id2 = [jdx, idx]
                        elif arr[jdx, idx] == 3:
                            id3 = [jdx, idx]
                        elif arr[jdx, idx] == 2026:
                            id2026 = [jdx, idx]
                shift = [cor[0][0] - id1[0], cor[0][1] - id1[1]]
                thesame = True
                for idx, item in enumerate([id1, id2, id3]):
                    diff = [cor[idx][0] - item[0], cor[idx][1] - item[1]]
                    if diff != shift:
                        thesame = False
                        break
                if thesame:
                    return f"{id2026[0] + shift[0]},{id2026[1] + shift[1]}"
    return None


def main():
    """
    main
    """

    filename = get_args()
    data = read_data(filename)

    # part 1
    arr, size = place_nodes(data)
    middle = size // 2
    print(f"Solution part1: {arr[(middle, middle)]}")

    # part 2
    ret = get_position(arr, size)
    print(f"Solution part2: {ret}")


if __name__ == '__main__':
    main()

# EOF

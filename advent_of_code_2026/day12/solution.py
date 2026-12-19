#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Advent of Code solution
"""

import argparse
from dijkstar import Graph, find_path, NoPathError


def get_args():
    """
    Cmd line argument parsing (preprocessing)
    """
    # Assign description to the help doc
    parser = argparse.ArgumentParser(
        description='Advent of code 2026 day 12')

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

    size = len(data[2])
    rooms_m = {}
    rooms_r = {}
    room_id = None
    room_rec = {}
    rec_lines = 0
    room_mun = {}
    mun_lines = 0

    for item in data:
        if not item:
            continue

        if "Room" in item:
            if room_id:
                rooms_r[room_id] = room_rec
                rooms_m[room_id] = room_mun
            room_id = item.split('"')[1]
            room_rec = {}
            room_mun = {}
            rec_lines = 0
            mun_lines = 0
            continue

        if item[0] in ['#', '.']:
            for idx, char in enumerate(item):
                room_mun[(mun_lines, idx)] = char
            mun_lines += 1
        else:
            for idx, char in enumerate(item):
                room_rec[(rec_lines, idx)] = char
            rec_lines += 1
    rooms_r[room_id] = room_rec
    rooms_m[room_id] = room_mun

    return size, rooms_r, rooms_m


def eval_mundane(size, room):
    """
    eval paths from-to for all possible paths in the room
    """
    size2 = size // 2
    points = {
        'left': (size2, 0),       # left
        'right': (size2, size - 1),   # rigt
        'top': (0, size2),           # top
        'bottom': (size - 1, size2)   # bottom
        }
    moves = [
        (0, -1),
        (0, +1),
        (-1, 0),
        (+1, 0),
    ]
    lens = {}
    for start_pos in points.values():
        paths = {}
        paths[start_pos] = 0
        queue = [start_pos]
        while queue:
            act = queue.pop()
            for move in moves:
                next_move = (move[0] + act[0], move[1] + act[1])
                if next_move not in room or room[next_move] != '.':
                    continue
                if next_move not in paths:
                    paths[next_move] = paths[act] + 1
                    queue.append(next_move)
                elif paths[next_move] > paths[act] + 1:
                    paths[next_move] = paths[act] + 1
                    queue.append(next_move)
        for point_pos in points.values():
            if point_pos == start_pos:
                # path to self always 0
                continue
            if point_pos not in paths:
                # non existent path
                continue
            if start_pos not in lens:
                lens[start_pos] = []
            lens[start_pos].append((point_pos, paths[point_pos]))
    return lens


def eval_mundanes(size, rooms_m):
    """
    eval paths from-to for all possible paths in mundanes
    """
    munds = {}
    for room, data in rooms_m.items():
        munds[room] = eval_mundane(size, data)

    return munds


def eval_recursive(base, size, rooms, links):
    """
    eval paths for one recursive step for one recursive
    """
    border_edges = {
        'top': [],
        'bottom': [],
        'left': [],
        'right': [],
    }
    # define graph
    graph = Graph()
    # add edges
    for idx in range(0, base):
        for jdx in range(0, base):
            child = rooms[(idx, jdx)]
            for key, values in links[child].items():
                key_pos = (key[0]+idx*size, key[1]+jdx*size)
                for value in values:
                    value_pos = (value[0][0] + idx*size, value[0][1] + jdx*size)
                    # add edges (separated part)
                    graph.add_edge(key_pos, value_pos, value[1])
                    graph.add_edge(value_pos, key_pos, value[1])
                    # add edges (interconnections)
                    if key[1] == 0 and jdx > 0:
                        # left inside border
                        graph.add_edge(key_pos, (key_pos[0], key_pos[1] - 1), 1)
                        graph.add_edge((key_pos[0], key_pos[1] - 1), key_pos, 1)
                    elif key[1] == size - 1 and jdx < size - 1:
                        # right inside border
                        graph.add_edge(key_pos, (key_pos[0], key_pos[1] + 1), 1)
                        graph.add_edge((key_pos[0], key_pos[1] + 1), key_pos, 1)
                    elif key[0] == 0 and idx > 0:
                        # top inside border
                        graph.add_edge(key_pos, (key_pos[0] - 1, key_pos[1]), 1)
                        graph.add_edge((key_pos[0] - 1, key_pos[1]), key_pos, 1)
                    elif key[0] == size - 1 and jdx < size - 1:
                        # bottom inside border
                        graph.add_edge(key_pos, (key_pos[0] + 1, key_pos[1]), 1)
                        graph.add_edge((key_pos[0] + 1, key_pos[1]), key_pos, 1)
                    if key_pos[0] == 0:
                        if key_pos not in border_edges['top']:
                            border_edges['top'].append(key_pos)
                    elif key_pos[0] == (base * size) - 1:
                        if key_pos not in border_edges['bottom']:
                            border_edges['bottom'].append(key_pos)
                    elif key_pos[1] == 0:
                        if key_pos not in border_edges['left']:
                            border_edges['left'].append(key_pos)
                    elif key_pos[1] == (base * size) - 1:
                        if key_pos not in border_edges['right']:
                            border_edges['right'].append(key_pos)

    new_links = {}
    # compute distances between edges
    for src_border in ['top', 'bottom', 'left', 'right']:
        for dst_border in ['top', 'bottom', 'left', 'right']:
            if src_border == dst_border:
                continue
            for src in border_edges[src_border]:
                for dst in border_edges[dst_border]:
                    try:
                        result = find_path(graph, src, dst)
                        distance = result.total_cost
                    except NoPathError:
                        distance = -1
                    if distance > -1:
                        if src not in new_links:
                            new_links[src] = []
                        new_links[src].append((dst, distance))
    return new_links


def eval_recursives(base, size, rooms_r, links):
    """
    eval paths for one recursive step for all recursives
    """
    new_links = {}
    for name, room in rooms_r.items():
        new_links[name] = eval_recursive(base, size, room, links)
    return new_links


def main():
    """
    main
    """

    filename = get_args()
    size, rooms_r, rooms_m = read_data(filename)

    links = eval_mundanes(size, rooms_m)

    actsize = size
    for _ in range(0, 9):
        print(".", end='', flush=True)
        links = eval_recursives(size, actsize, rooms_r, links)
        actsize = actsize * size
    res = list(links['T'].values())[0][0][1]
    print(f"\nSolution part1: {res}")


if __name__ == '__main__':
    main()

# EOF

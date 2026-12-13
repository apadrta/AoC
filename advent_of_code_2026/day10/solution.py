#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Advent of Code solution
"""

import argparse
from copy import deepcopy
import heapq

def get_args():
    """
    Cmd line argument parsing (preprocessing)
    """
    # Assign description to the help doc
    parser = argparse.ArgumentParser(
        description='Advent of code 2026 day 10')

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

    labs = []
    new = []
    for item in data:
        if item:
            new.append(item)
        else:
            labs.append(new)
            new = []
    if new:
       labs.append(new)
    
    return labs

MOVES = {
    'D': (+1, 0),
    'U': (-1, 0),
    'L': (0, -1),
    'R': (0, +1),
}


def convert_data(lab):
    """
    convert text representation to usable
    """
    # identify POIs
    size_r = len(lab)
    size_c = len(lab[0])
    robots = []
    shelters = []
    for idx in range(1, size_r - 1):
        for jdx in range(1, size_c - 1):
            if lab[idx][jdx] == '@':
                robots.append((idx, jdx))
            if lab[idx][jdx] == 'S':
                shelters.append((idx, jdx))
    transits = []
    for robot in robots:
        trans = {}
        pos = robot
        checks = [pos]
        while checks:
           act = checks.pop()
           if act not in trans:
               trans[act] = {}
           for key, value in MOVES.items():
               new_pos = (act[0] + value[0], act[1] + value[1])
               if lab[new_pos[0]][new_pos[1]] in ['.', '@', 'S']:
                   trans[act][key] = new_pos
                   if new_pos not in trans:
                       checks.append(new_pos)
        transits.append(trans)
    return transits, robots, shelters


def normalize(trans, start, end):
    """
    normalize transitions -> start is always on (1, 1)
    """
    if start == (1, 1):
        return trans, start, end
    norm = (start[0] - 1, start[1] - 1)
    nstart = (1, 1)
    nend = (end[0] - norm[0], end[1] - norm[1])
    ntrans = {}
    for key, values in trans.items():
        newkey = (key[0] - norm[0], key[1] - norm[1])
        ntrans[newkey] = {}
        for direction, target in values.items():
             ntrans[newkey][direction] = (target[0] - norm[0], target[1] - norm[1])
    return ntrans, nstart, nend


def unite_transits(transits, robots, shelters):
    """
    unite separate state automats into one 
    (works for relative small number of separate states)
    """
    urobots = tuple(robots)
    ushelters = tuple(shelters)
    utrans = {}
    pos = urobots
    checks = [pos]
    while checks:
        act = checks.pop()
        if act not in utrans:
            utrans[act] = {}
        for key in MOVES:
            new_pos = []
            for idx, trans in enumerate(transits):
                new_pos.append(tuple(trans[act[idx]][key]))
            new_pos = tuple(new_pos)
            utrans[act][key] = new_pos
            if new_pos in utrans:
                continue
            checks.append(new_pos)
    return utrans, urobots, ushelters


def shortest_path(transits, start, target):
    """
    find shortest path through state automat from start to target
    (works for single or united transits)
    """
    # find target
    visited = {start: 0}
    states = [start]
    while states:
        act =  states.pop(0)
        for key, item in transits[act].items():
            if item not in visited:
                visited[item] = visited[act] + 1
                states.append(item)
                continue
            if visited[item] > visited[act] +1:
                visited[item] = visited[act] + 1
                states.append(item)
    # find path
    path = []
    act = target
    while act != start:
        path.append(act)
        for key, value in transits[act].items():
            if visited[value] == visited[act] - 1:
                act = value
    path.append(start)
    path = list(reversed(path))
    return visited[target], path


def eval_posval(optimal, trans):
    """
    eval all available positions for given optimal path
    """
    evalpos = {}
    for idx, value in enumerate(reversed(optimal)):
        evalpos[value] = idx
    states = deepcopy(optimal)
    while states:
        act = states.pop()
        for move in MOVES:
            if move not in trans[act]:
                continue
            next_pos = trans[act][move]
            if next_pos not in evalpos:
                evalpos[next_pos] = evalpos[act] + 1
                states.append(next_pos)
                continue
            if evalpos[next_pos] > evalpos[act] + 1:
                evalpos[next_pos] = evalpos[act] + 1
                states.append(next_pos)
    return evalpos


def shortest_path_multi(transits, start, target, optimals):
    """
    search for combined states using A*
    """
    # preprocess
    posvals = []
    for idx, optimal in enumerate(optimals):
        posval = eval_posval(optimal, transits[idx])
        posvals.append(posval)

    # find target
    size = len(transits)
    act = [start] * size
    act = tuple(act)
    goal = [target] * size
    goal = tuple(goal)
    visited = {act: 0}
    states = []
    heapq.heappush(states, (0, act))
    tmpx = 0
    target_len = -1
    while states:
        criterion, act = heapq.heappop(states)
        tmpx += 1
        if tmpx % 10000 == 0:
            # print(f'{tmpx}, nstates = {len(states)}, act={act}, criterion={criterion}, min goal = {target_len}')
            print('*', end='', flush=True)
        # peform move
        for next_move in MOVES:
            # generate new state
            new_state = []
            for idx in range(0, size):
                if next_move in transits[idx][act[idx]]:
                    new_state.append(transits[idx][act[idx]][next_move])
                else:
                    new_state.append(act[idx])
            new_state = tuple(new_state)
            # evaluate new state
            state_crit = 0
            state_crit_max = 0
            for idx in range(0,size):
                crit = posvals[idx][new_state[idx]]
                state_crit += crit
                if crit > state_crit_max:
                    state_crit_max = crit
            if state_crit == 0:
                if target_len == -1:
                    target_len = visited[act] + 1
                elif target_len > visited[act] + 1:
                    target_len = visited[act] + 1
            # stop further processing of states without change of getting better result
            if target_len > -1:
                if visited[act] + 1> target_len:
                    # cannot achieve shorter path when already longer
                    continue
                if state_crit_max + visited[act] + 1 > target_len:
                    # already walked path + minimal neccessary path is longer than already achieved
                    continue
            # add state to processing
            if new_state not in visited:
                visited[new_state] = visited[act] + 1
                #states.append(new_state)
                heapq.heappush(states, (state_crit, new_state))
                continue
            if visited[new_state] > visited[act] +1:
                visited[new_state] = visited[act] + 1
                #states.append(new_state)
                heapq.heappush(states, (state_crit, new_state))
    print()
    return target_len


def main():
    """
    main
    """
    # read data
    filename = get_args()
    data = read_data(filename)

    # part 1 + part 2
    muls = 1
    muls2 = 1
    for item in data:
        # list maze
        for line in item:
            print(line)
        # processing part 1 (and preparation for part 2)
        transits, robots, shelters = convert_data(item)
        nums = 0
        nums2 = 1
        optimals = []
        ntransits = []
        for idx, trans in enumerate(transits):
            ntrans, nstart, nend =  normalize(deepcopy(trans), robots[idx], shelters[idx])
            ntransits.append(ntrans)
            num, optimal = shortest_path(ntrans, nstart, nend)
            optimals.append(optimal)
            nums += num
        muls *= nums
        # processing part 2
        nums2 = shortest_path_multi(ntransits, nstart, nend, optimals)
        muls2 *= nums2

    print(f"Solution part1: {muls}")
    print(f"Solution part2: {muls2}")

if __name__ == '__main__':
    main()

# EOF

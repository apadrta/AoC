#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Advent of Code 2026, day 9."""

import argparse
import heapq
from collections import deque
from copy import deepcopy


SHAPES = "-|JF7L"


def get_args():
    """
    Cmd line argument parsing (preprocessing)
    """
    # Assign description to the help doc
    parser = argparse.ArgumentParser(
        description='Advent of code 2026 day 9')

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
    with open(filename, "r", encoding="utf8") as handle:
        rows = [list(line.strip()) for line in handle if line.strip()]

    if not rows:
        raise ValueError("Input is empty")

    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("Input grid is not rectangular")

    # Add a one-cell border so neighbor checks do not need boundary tests.
    return ([['#'] * (width + 2)]
            + [['#'] + row + ['#'] for row in rows]
            + [['#'] * (width + 2)])


def create_lists():
    """
    Create supporting lists
    """
    conns = {
        '-': [[0, -1], [0, 1]],
        '|': [[-1, 0], [1, 0]],
        'F': [[0, 1], [1, 0]],
        'L': [[0, 1], [-1, 0]],
        '7': [[0, -1], [1, 0]],
        'J': [[0, -1], [-1, 0]],
        '.': [],
        '#': [],
    }

    blocks = {}
    for key, values in conns.items():
        if key in '-|':
            blocks[key] = [values[0][::-1], values[1][::-1]]
        elif key in 'FL7J':
            blocks[key] = [[-x for x in direction] for direction in values]
        else:
            blocks[key] = []
    blocks['#'] = [[0, 1], [0, -1], [1, 0], [-1, 0]]
    return conns, blocks


def place_known_shapes(data, conns, blocks):
    """
    Place shapes, ehere two connections or two blocking sides are known.
    """
    size_r, size_c = len(data), len(data[0])
    changed = True

    while changed:
        changed = False
        for row in range(1, size_r - 1):
            for col in range(1, size_c - 1):
                if data[row][col] != '.':
                    continue

                for shape, shape_dirs in conns.items():
                    if shape in '.#':
                        continue

                    near_connections = 0
                    for dr, dc in shape_dirs:
                        nr, nc = row + dr, col + dc
                        neighbor = data[nr][nc]
                        if any((nr + rr, nc + cc) == (row, col)
                               for rr, cc in conns[neighbor]):
                            near_connections += 1

                    near_blocks = 0
                    for dr, dc in blocks[shape]:
                        nr, nc = row + dr, col + dc
                        neighbor = data[nr][nc]
                        if any((nr + rr, nc + cc) == (row, col)
                               for rr, cc in blocks[neighbor]):
                            near_blocks += 1

                    if near_blocks == 2 or near_connections == 2:
                        data[row][col] = shape
                        changed = True
                        break
    return data


def count_microseconds(data):
    """
    Evaluate the time for printing the board
    """
    times = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
    total = 0
    for row in range(1, len(data) - 1):
        for col in range(1, len(data[row]) - 1):
            shape = data[row][col]
            if shape in times:
                total += (row + 1000 * (col - 1)) * times[shape]
    return total


def _next_unvisited_neighbor(pos, tile, parts, data, conns):
    """
    Return a neighboring unvisited pipe that connects back, if any.
    """
    row, col = pos
    for dr, dc in conns[tile]:
        neighbor_pos = (row + dr, col + dc)
        if neighbor_pos not in parts:
            continue
        neighbor_tile = data[neighbor_pos[0]][neighbor_pos[1]]
        if [-dr, -dc] in conns[neighbor_tile]:
            return neighbor_pos
    return None


def color_parts(data, conns):
    """
    Split the already-present pipe tiles into individual wires.
    """
    parts = {
        (row, col)
        for row in range(1, len(data) - 1)
        for col in range(1, len(data[row]) - 1)
        if data[row][col] in '|-J7LF'
    }

    wires = {}
    while parts:
        item = min(parts)
        parts.remove(item)
        wire_id = len(wires) + 1
        tile = data[item[0]][item[1]]
        wire = {
            'id': wire_id,
            'start': item,
            'end': item,
            'parts': [item],
            'start_tile': tile,
            'end_tile': tile,
        }
        wires[wire_id] = wire

        current = item
        first_dir = conns[tile][0]
        candidate = (item[0] + first_dir[0], item[1] + first_dir[1])
        if candidate in parts:
            candidate_tile = data[candidate[0]][candidate[1]]
            if [-first_dir[0], -first_dir[1]] in conns[candidate_tile]:
                current = candidate
                while current in parts:
                    parts.remove(current)
                    wire['parts'].append(current)
                    wire['start'] = current
                    current_tile = data[current[0]][current[1]]
                    wire['start_tile'] = current_tile
                    nxt = _next_unvisited_neighbor(current, current_tile,
                                                   parts, data, conns)
                    if nxt is None:
                        break
                    current = nxt

        current = item
        second_dir = conns[tile][1]
        candidate = (item[0] + second_dir[0], item[1] + second_dir[1])
        if candidate in parts:
            candidate_tile = data[candidate[0]][candidate[1]]
            if [-second_dir[0], -second_dir[1]] in conns[candidate_tile]:
                current = candidate
                while current in parts:
                    parts.remove(current)
                    wire['parts'].append(current)
                    wire['end'] = current
                    current_tile = data[current[0]][current[1]]
                    wire['end_tile'] = current_tile
                    nxt = _next_unvisited_neighbor(current, current_tile,
                                                   parts, data, conns)
                    if nxt is None:
                        break
                    current = nxt

    return wires


def color_lagoons(data):
    """
    Find connected components of empty cells (the lagoons)
    """
    dots = {
        (row, col)
        for row in range(1, len(data) - 1)
        for col in range(1, len(data[row]) - 1)
        if data[row][col] == '.'
    }

    lagoons = {}
    neighbors = ((0, 1), (0, -1), (1, 0), (-1, 0))

    while dots:
        start = min(dots)
        dots.remove(start)
        queue = deque([start])
        lagoon = [start]

        while queue:
            row, col = queue.popleft()
            for dr, dc in neighbors:
                neighbor = (row + dr, col + dc)
                if neighbor in dots:
                    dots.remove(neighbor)
                    queue.append(neighbor)
                    lagoon.append(neighbor)

        lagoons[len(lagoons) + 1] = lagoon

    return lagoons


def process_lagoon(wires, lag, conns):
    """
    Enumerate valid ways to fill one lagoon and connect its wire ends.
    """
    lagoon_cells = set(lag)
    nodes = {}          # endpoint position -> wire id
    tile_shapes = {}    # endpoint position -> existing endpoint tile shape
    lnodes = []         # endpoint positions that must be connected
    endpoints = []      # lagoon cells adjacent to wire endpoints

    for wire in wires.values():
        used_values = set()

        for endpoint_name, tile_name in (('start', 'start_tile'),
                                         ('end', 'end_tile')):
            endpoint = wire[endpoint_name]
            tile = wire[tile_name]
            for dr, dc in conns[tile]:
                adjacent = (endpoint[0] + dr, endpoint[1] + dc)
                if adjacent in lagoon_cells and adjacent not in used_values:
                    used_values.add(adjacent)
                    lnodes.append(endpoint)
                    nodes[endpoint] = wire['id']
                    endpoints.append(adjacent)
                    tile_shapes[endpoint] = tile
                    break

    if len(lnodes) % 2:
        return []

    n_wires = len(lnodes) // 2
    initial_state = {
        'nodes': list(lnodes),
        'dots': list(lag),
        'currpos': None,
        'currstart': None,
        'currtile': None,
        'placed': [],
        'connections': [],
    }

    states = deque([initial_state])
    valid_states = []
    seen_valid = set()

    while states:
        act = states.popleft()

        if len(act['connections']) == n_wires:
            if act['nodes'] or act['dots']:
                continue

            state_key = (tuple(sorted(act['connections'])),
                         frozenset(act['placed']))
            if state_key not in seen_valid:
                seen_valid.add(state_key)
                valid_states.append(act)
            continue

        if act['currpos'] is None:
            if not act['nodes']:
                continue
            act['currpos'] = act['nodes'].pop(0)
            act['currtile'] = tile_shapes[act['currpos']]
            act['currstart'] = nodes[act['currpos']]

        next_pos = None
        for dr, dc in conns[act['currtile']]:
            candidate = (act['currpos'][0] + dr,
                         act['currpos'][1] + dc)
            if candidate in act['dots']:
                next_pos = candidate
                break

        if next_pos is None:
            connected = False
            for dr, dc in conns[act['currtile']]:
                candidate = (act['currpos'][0] + dr,
                             act['currpos'][1] + dc)
                reverse = [-dr, -dc]

                if candidate not in act['nodes']:
                    continue
                if reverse not in conns[tile_shapes[candidate]]:
                    continue

                other_wire = nodes[candidate]
                connection = tuple(sorted((act['currstart'], other_wire)))

                if act['currstart'] == other_wire:
                    continue
                if connection in act['connections']:
                    continue

                new_state = deepcopy(act)
                new_state['nodes'].remove(candidate)
                new_state['connections'].append(connection)
                new_state['currpos'] = None
                new_state['currstart'] = None
                new_state['currtile'] = None
                states.append(new_state)
                connected = True
                break

            if not connected:
                continue
            continue

        for shape in SHAPES:
            if not any((next_pos[0] + dr, next_pos[1] + dc) == act['currpos']
                       for dr, dc in conns[shape]):
                continue

            # Do not place a shape that blocks other endpoint.
            fine = True
            if next_pos in endpoints:
                for checknode in act['nodes']:
                    adjacent_to_endpoint = any(
                        (checknode[0] + dr, checknode[1] + dc) == next_pos
                        for dr, dc in conns[tile_shapes[checknode]]
                    )
                    if not adjacent_to_endpoint:
                        continue

                    connects_back = any(
                        (next_pos[0] + dr, next_pos[1] + dc) == checknode
                        for dr, dc in conns[shape]
                    )
                    if not connects_back:
                        fine = False
                        break

            if not fine:
                continue

            new_state = deepcopy(act)
            new_state['currpos'] = next_pos
            new_state['currtile'] = shape
            new_state['placed'].append((next_pos, shape))
            new_state['dots'].remove(next_pos)
            states.append(new_state)

    return valid_states


def assign_wires_to_lagoons(wires, lagoons, conns):
    """
    Calculate all valid configurations for each lagoon.
    """
    all_states = []
    for index, lagoon in lagoons.items():
        print(".", end="", flush=True)
        states = process_lagoon(wires, lagoon, conns)
        all_states.append(states)
    print('')
    return all_states


def get_proper_assigns(assigns):
    """
    Choose one configuration per lagoon so all wires form one circuit.
    """
    size = len(assigns)
    if any(not lagoon_assignments for lagoon_assignments in assigns):
        return []
    if size == 0:
        return []

    processing_order = sorted(range(size), key=lambda index: len(assigns[index]))

    initial_state = {
        'components': {},
        'last_id': 0,
        'choices': {},
    }

    queue = []
    state_count = 0
    heapq.heappush(queue, (0, state_count, initial_state))
    goals = []

    while queue:
        _, _, act = heapq.heappop(queue)
        depth = len(act['choices'])
        if depth == size:
            continue

        original_lagoon_index = processing_order[depth]
        lagoon_assignments = assigns[original_lagoon_index]

        for assignment_index, assignment in enumerate(lagoon_assignments):
            new_state = deepcopy(act)
            new_state['choices'][original_lagoon_index] = assignment_index
            invalid = False
            goal_found = False

            for connection_index, connection in enumerate(assignment['connections']):
                first, second = connection
                first_component = None
                second_component = None

                for component_id, endpoints in new_state['components'].items():
                    if first in endpoints:
                        first_component = component_id
                    if second in endpoints:
                        second_component = component_id

                if first_component is None and second_component is None:
                    # Start a new path/component.
                    new_state['components'][new_state['last_id']] = [first, second]
                    new_state['last_id'] += 1

                elif first_component is not None and second_component is None:
                    # Extend the first component at its endpoint.
                    endpoints = new_state['components'][first_component]
                    if first not in endpoints:
                        invalid = True
                        break
                    new_state['components'][first_component] = [
                        second if endpoint == first else endpoint
                        for endpoint in endpoints
                    ]

                elif first_component is None and second_component is not None:
                    # Extend the second component at its endpoint.
                    endpoints = new_state['components'][second_component]
                    if second not in endpoints:
                        invalid = True
                        break
                    new_state['components'][second_component] = [
                        first if endpoint == second else endpoint
                        for endpoint in endpoints
                    ]

                elif first_component == second_component:
                    # This edge closes a cycle. It is acceptable only if it closes the last component
                    is_final_edge = (
                        depth == size - 1
                        and connection_index == len(assignment['connections']) - 1
                    )
                    if is_final_edge and len(new_state['components']) == 1:
                        goals.append([
                            new_state['choices'][index]
                            for index in range(size)
                        ])
                        goal_found = True
                    else:
                        invalid = True
                    break

                else:
                    # Join two different path components.
                    first_endpoints = new_state['components'][first_component]
                    second_endpoints = new_state['components'][second_component]
                    if first not in first_endpoints or second not in second_endpoints:
                        invalid = True
                        break

                    merged = first_endpoints + second_endpoints
                    merged.remove(first)
                    merged.remove(second)
                    new_state['components'][first_component] = merged
                    del new_state['components'][second_component]

            if invalid or goal_found:
                continue

            if len(new_state['choices']) < size:
                state_count += 1
                next_criterion = size - len(new_state['choices']) + 1
                heapq.heappush(queue, (next_criterion, state_count, new_state))

    return goals


def make_circuit_great_again(data, choices, assigns):
    """
    Apply a choice vector in original lagoon order to the board.
    """
    if len(choices) != len(assigns):
        raise ValueError("Choice vector does not match the number of lagoons")

    for lagoon_index, choice_index in enumerate(choices):
        selected = assigns[lagoon_index][choice_index]
        for position, shape in selected['placed']:
            data[position[0]][position[1]] = shape
    return data


def main():
    """
    main
    """
    filename = get_args()
    data = read_data(filename)
    conns, blocks = create_lists()

    # Part 1
    place_known_shapes(data, conns, blocks)
    # visualize
    for row in data:
        print(''.join(row))
    result = count_microseconds(data)
    print(f"Solution part1: {result}")

    # Part 2
    wires = color_parts(data, conns)
    lagoons = color_lagoons(data)
    assignments = assign_wires_to_lagoons(wires, lagoons, conns)
    choices = get_proper_assigns(assignments)
    if not choices:
        print("No solution for part 2 found")
        return
    full = make_circuit_great_again(data, choices[0], assignments)
    # visualize
    for row in full:
        print(''.join(row))
    result = count_microseconds(full)
    print(f"Solution part2: {result}")


if __name__ == '__main__':
    main()

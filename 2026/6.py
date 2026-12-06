import argparse
import time
from math import sqrt
from collections import defaultdict
parser = argparse.ArgumentParser()
parser.add_argument("--test", action="store_true", help="Enable test mode")
args = parser.parse_args()

test = args.test
day = 6  # current day

if test:
    filename = f'./inputs/{day}_test.txt'
    prefix = '[test]'
else:
    filename = f'./inputs/{day}.txt'
    prefix = ''

with open(filename, 'r') as f:
    # all non empty lines already trimmed
    data = [line.strip() for line in f if line.strip()]

# helpers


def parse_input(data: list[str]) -> dict[int, set[int]]:
    connections: dict[int, set[int]] = defaultdict(set)
    for line in data:
        first, second = line.split('-')
        start = int(first)
        connected = list(map(int, second.split(',')))
        # keep track of connection from both sides
        connections[start].update(connected)
        for c in connected:
            connections[c].add(start)
    return connections


def find_corner(connections: dict[int, set[int]]) -> int:
    for k, v in connections.items():
        if len(v) == 2:
            return k
    return -1  # unreachable


def are_connected(connections: dict[int, set[int]], p1: int, p2: int) -> bool:
    if p1 in connections[p2]:
        return True
    return False


def next_in_line(connections: dict[int, set[int]], prev: int, curr: int) -> int:
    for neighbor in connections[curr]:
        # not prev and not one which is connected to neighbors of prev
        if neighbor == prev:
            continue
        connected = False
        for c in connections[neighbor]:
            if c != curr and c in connections[prev]:
                connected = True
        if not connected:
            return neighbor
    return -1  # unreachable


    # part 1
part1_start = time.perf_counter()


connections = parse_input(data)
# since it's a square grid with a center it must be the square
# of an odd number
n_dots = len(connections)
side_len = int(sqrt(n_dots))
assert side_len % 2 == 1
# to get to the center, follow the first line up until
# the midpoint then go down
# - corner has only 2 neighbors, follow one of the two
# - side midpoint has 3 neighbors, 2 with 3 neighbors, 1 with 4 (the one to follow)
# - for the inner point, all have 4 neighbors but
#   - 1 is the one i came from
#   - 2 are the neighbors of the point i came from
#   - the last one is the one to follow
midpoint_location = side_len // 2 + 1
starting_corner = find_corner(connections)
# chose one neighbor
next = list(connections[starting_corner])[0]
# track previous and current point
prev = starting_corner
curr = next
# follow the line until the midpoint
for _ in range(midpoint_location - 2):
    next = next_in_line(connections, prev, curr)
    # update tracking
    prev = curr
    curr = next
# find the first point going down, the one with 4 neighbors out
# of the neighbors of the current point
for neighbor in connections[curr]:
    if len(connections[neighbor]) == 4:
        prev = curr
        curr = neighbor
        break

# go down again until the center
for _ in range(midpoint_location - 2):
    next = next_in_line(connections, prev, curr)
    # update tracking
    prev = curr
    curr = next
# the last point should be the center
center = curr


part1_time = time.perf_counter() - part1_start
print(f'{prefix}[2026_day{day}] part 1: {center}')
print(f"Took {part1_time:.6f} seconds")

# part 2
part2_start = time.perf_counter()

part2_time = time.perf_counter() - part2_start
print(f'{prefix}[2026_day{day}] part 2: {3}')
print(f"Took {part2_time:.6f} seconds")

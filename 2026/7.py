import matplotlib.pyplot as plt
import argparse
import time
from typing import Callable, NamedTuple, Optional
parser = argparse.ArgumentParser()
parser.add_argument("--test", action="store_true", help="Enable test mode")
args = parser.parse_args()

test = args.test
day = 7  # current day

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


class Point(NamedTuple):
    x: int
    y: int

    def __str__(self) -> str:
        return f'{self.x},{self.y}'


class UnknownPoint(NamedTuple):
    # name of the points needed to compute this one
    prereq: list[str]
    # function to call when the prerequisite are satisfied to get the point
    function: Callable[..., Point]


def parse_input(data: list[str]) -> tuple[dict[str, Point], dict[str, UnknownPoint]]:
    # return 2 dictionaries:
    # - dictionary with known points, with their coordinates
    # - dictionary of unknown points, with the function to find them
    known_points: dict[str, Point] = {}
    unknown_points: dict[str, UnknownPoint] = {}
    for line in data:
        parts = line.split()
        # len = 4 is coords, 5 is relative, 6 is between
        match len(parts):
            case 4:
                x, y = tuple(map(int, parts[-1].split(',')))
                known_points[parts[0]] = Point(x, y)
            case 5:
                prereq = [parts[-1]]
                dx, dy = tuple(map(int, parts[2].split(',')))
                unknown_points[parts[0]] = UnknownPoint(prereq, lambda points, p=prereq[0], dx=dx, dy=dy: Point(
                    points[p].x + dx, points[p].y + dy))
            case 6:
                prereq = [parts[3], parts[5]]
                unknown_points[parts[0]] = UnknownPoint(prereq, lambda points, p1=prereq[0], p2=prereq[1]: Point(
                    int((points[p1].x+points[p2].x)/2), int((points[p1].y+points[p2].y)/2)))
    return known_points, unknown_points


def find_point(known_points: dict[str, Point], unknown_points: dict[str, UnknownPoint], to_find: str, verbose=False):
    # sanity check
    assert to_find in known_points or to_find in unknown_points, f'impossible to find {to_find}'
    if verbose:
        print(f'finding point: {to_find}')
    # keep following the list of requirements for TO_FIND until they are all satisfied
    # keep a stack for requirements, go depth first
    reqs: list[str] = [to_find]
    while to_find not in known_points:
        if verbose:
            print(reqs)
        # last added element is the top of the stack
        to_check = reqs[-1]
        if to_check in unknown_points:
            if all(p in known_points for p in unknown_points[to_check].prereq):
                # if prereq are all known, compute the point and add it to the known_points
                known_points[to_check] = unknown_points[to_check].function(
                    known_points)
                del unknown_points[to_check]
                # remove from the stack of points to check
                reqs.pop()
                if verbose:
                    print(f'pop: {reqs}')
            else:
                # add requirements of the current element to stack for checking
                reqs.extend(unknown_points[to_check].prereq)
                if verbose:
                    print(f'add: {reqs}')
        elif to_check in known_points:
            # remove from the stack
            reqs.pop()
            if verbose:
                print(f'pop: {reqs}')
        else:
            # neither in known or unkonw points, should never get here
            raise RuntimeError(f'point {to_check} is unknown')


# part 1
part1_start = time.perf_counter()

to_find = 'SHOVEL'
known_points, unknown_points = parse_input(data)
find_point(known_points, unknown_points, to_find, verbose=test)

part1_time = time.perf_counter() - part1_start
print(f'{prefix}[2026_day{day}] part 1: {known_points[to_find]}')
print(f"Took {part1_time:.6f} seconds")

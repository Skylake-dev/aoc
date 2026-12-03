# roygbvroygbvroygbvroygbvroygbv....
# need to compute the distance between each step of the program
# e.g.
# obbvb
# r -> o 1 distance
# o -> b 3 distance
# b -> b 6 distance
# b -> v 1 distance
# v -> b 5 distance
# total distance = 16

# distance between symbol pairs is fixed since the pattern repeats
# distances: dict[str, int] = {
#     'ro': 1,
#     ...
#     'rv': 5,
#     'rr': 6,
#     'oy': 1,
#     ...
#     'or': 5,
#     'oo': 6,
#     ...
# }
from collections import Counter
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--test", action="store_true", help="Enable test mode")
args = parser.parse_args()

test = args.test

if test:
    filename = './inputs/2_test.txt'
else:
    filename = './inputs/2.txt'


def run_program(program: str) -> int:
    # run the program by checking each pair of character and adding the distance
    total_distance = 0
    for i in range(len(program) - 1):
        pair = program[i:i + 2]
        total_distance += distances[pair]
    return total_distance


# read the program
program: str = ''
with open(filename, 'r') as f:
    # the initial point is not specified in input, it's always r
    program = 'r' + f.readline().strip()

pattern = 'roygbv'
distances: dict[str, int] = {}
for i, c1 in enumerate(pattern):
    # rotate string by one position, omitting the current character
    for j, c2 in enumerate(pattern[i+1:] + pattern[:i]):
        distances[c1+c2] = j+1
    distances[c1+c1] = 6

total_distance = run_program(program)

print(f'[2026_day2] part 1: {total_distance}')


# get how many letters i have
letter_count: dict[str, int] = dict(Counter(program))

# furthest travel is always between the same letters, put them all in a row
# then the next letter is the one that is the furthest from 'r'
# the next next letter is the one furthest from that one, and so on

# precompute them and sort them by distance
furthest_letter: dict[str, str] = {}
for i, l in enumerate(pattern):
    # left rotate and reverse
    furthest_letter[l] = (pattern[i+1:] + pattern[:i])[::-1]

rearranged_program: str = ''
# first add all 'r' back and remove them from available
rearranged_program += 'r'*letter_count['r']
del letter_count['r']
last_added = 'r'
for c in furthest_letter[last_added]:
    if c in letter_count:
        # found the furthest letter, add all to program
        rearranged_program += c*letter_count[c]
        del letter_count[c]
        last_added = c

total_distance = run_program(rearranged_program)

print(f'[2026_day2] part 2: {total_distance}')

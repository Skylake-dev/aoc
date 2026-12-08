from math import sqrt
import argparse
import time
parser = argparse.ArgumentParser()
parser.add_argument("--test", action="store_true", help="Enable test mode")
args = parser.parse_args()

test = args.test
day = 8  # current day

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


def parse_input(data: list[str]) -> tuple[str, int, int]:
    seed = data[0].split()[-1]
    start = int(data[1].split()[-1])
    length = int(data[2].split()[-1])
    return seed, start, length


def find_step(offset: int) -> int:
    # step number (1-indexed) for this offset (len - len(seed))
    return int((sqrt(8*offset)-1)/2) + 1  # round up


# part 1
part1_start = time.perf_counter()

seed, start, length = parse_input(data)
min_len = start + length
# starting condition
extended_seed = seed
step = 1
while len(extended_seed) < min_len:
    # 1-indexed positions, copy step letters starting from step
    # and attach them in reverse at the end
    extension = extended_seed[step-1:2*step-1][::-1]
    extended_seed += extension
    step += 1

password = extended_seed[start-1:start-1+length]

part1_time = time.perf_counter() - part1_start
print(f'{prefix}[2026_day{day}] part 1: {password}')
print(f"Took {part1_time:.6f} seconds")

# part 2
part2_start = time.perf_counter()

# well that was obvious....
offset = 100000000000000
start = start + offset
# i need a way to "fold" from the target index
# back to a character in the original string
# like char X at position p came from q, that came from r,
# that came from 3 in the initial seed
# first i would need to know in which point of the
# extension the current character falls into
# one thing is that the total len is the sum of steps + seed
# so len(seed) + n_steps*(n_steps+1)/2
password = ''

# to avoid confusion, keep all 1-based index
# check all positions
for pos in range(start, start+length):
    # keep folding down until i get the the starting string
    while pos > len(seed):
        # determine the step which i am at by solving n**2 + n - 2*offset
        step: int = find_step(pos-len(seed))
        # determine the starting position (0 indexed) for that step
        step_start_pos: int = (step-1)*step//2 + len(seed) + 1
        # determine at which offset i am in the step
        step_offset = pos - step_start_pos
        # the step tells me the position from which i start copy
        # so i can know from what position the character at the current
        # position has been copied from, so repeat from there
        # remember to reverse the pos so step + (step - step_offset) - 1
        pos = 2*step - step_offset - 1
    password += seed[pos-1]  # here i need 0 based index


part2_time = time.perf_counter() - part2_start
print(f'{prefix}[2026_day{day}] part 2: {password}')
print(f"Took {part2_time:.6f} seconds")

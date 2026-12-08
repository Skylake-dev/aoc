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

part2_time = time.perf_counter() - part2_start
print(f'{prefix}[2026_day{day}] part 2: {day}')
print(f"Took {part2_time:.6f} seconds")

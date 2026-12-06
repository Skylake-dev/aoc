from collections.abc import Callable
import argparse
import time
parser = argparse.ArgumentParser()
parser.add_argument("--test", action="store_true", help="Enable test mode")
args = parser.parse_args()

test = args.test
day = 5  # current day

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
# input is a single line
buttons = data[0]


def get_button_labels(buttons: str) -> list[str]:
    # buttons are square brackets separated by space
    labels = [b.replace('[', '').replace(']', '') for b in buttons.split()]
    return labels


def parse_buttons(labels: list[str]) -> dict[str, Callable[[int], int]]:
    # associate a function to each button
    functions: dict[str, Callable[[int], int]] = {}
    for lab in labels:
        # single char, it's a number, do *10 + number
        # others are idnetifiable by the first char
        # so today i also learned that using lambda in a loop with
        # shared variables is a bad idea as val is shared across lambdas
        # and will be overwritten. need to define the default argument
        if len(lab) == 1:
            val = int(lab)
            functions[lab] = lambda x, val=val: x*10 + val
        elif lab.startswith('*'):
            val = int(lab.removeprefix('*'))
            functions[lab] = lambda x, val=val: x*val
        elif lab.startswith('/'):
            val = int(lab.removeprefix('/'))
            functions[lab] = lambda x, val=val: x//val
        elif lab.startswith('o'):
            functions[lab] = lambda x: int(oct(x)[2:])  # remove 0o prefix
        elif lab.startswith('b'):
            functions[lab] = lambda x: x//10  # remove last digit
        else:  # this is the digit conversion
            d1 = lab[0]
            d2 = lab[3]
            functions[lab] = lambda x, d1=d1, d2=d2: int(
                str(x).replace(d1, d2))
    return functions


# part 1
part1_start = time.perf_counter()

STARTING_VALUE = 0
labels = get_button_labels(buttons)
functions = parse_buttons(labels)
possible_numbers: set[int] = set()
# 0 is always a possibility (no button pressed)
possible_numbers.add(0)
# basically i need to test all combinations, except the ones
# that start with one or more modifiers, since that will be a no-op
# --> all combination must have only one or more single digits as prefix
# get all single digit additions (or zero conversion)
single_digits: list[str] = list(
    filter(lambda x: len(x) == 1 or x[0] == '0', labels))
# a possible optimization would be to skip button modifiers if the result
# is already 0
for b1 in single_digits:
    # add all button numbers
    res1 = functions[b1](STARTING_VALUE)
    possible_numbers.add(res1)
    for b2 in functions.keys():
        # add all 2 button numbers
        res2 = functions[b2](res1)
        possible_numbers.add(res2)
        for b3 in functions.keys():
            res3 = functions[b3](res2)
            possible_numbers.add(res3)
            if test:
                print(f'{b1} {b2} {b3} -> {res1} {res2} {res3}')
if test:
    print(possible_numbers)

part1_time = time.perf_counter() - part1_start
print(f'{prefix}[2026_day{day}] part 1: {sum(possible_numbers)}')
print(f"Took {part1_time:.6f} seconds")

# part 2
part2_start = time.perf_counter()

# here i can press as many buttons as i want, except that i
# only need to count numbers up to 4 digits
# numbers from step 1 are surely less than 4 digits since they
# are at most 3 buttons and the largest possible is 999 (9*9*9)
# for each number just keep pressing buttons until it exceeds 4 digits
# repeat until i add no more numbers


def press_one_more(number: int) -> list[int]:
    # already filters >9999 numbers
    results: list[int] = []
    for button in functions.keys():
        res = functions[button](number)
        if res <= 9999:
            results.append(res)
    return results


# a do-while sometimes would be helpful
newly_added: set[int] = set()
# first run using previous numbers
for number in possible_numbers:
    for r in press_one_more(number):
        if r not in possible_numbers:
            newly_added.add(r)
# keep track of the newly_added numbers
possible_numbers.update(newly_added)
if test:
    print(f'new: {len(newly_added)} (total: {len(possible_numbers)})')

# iterate until no more numbers are added
while (len(newly_added) != 0):
    new_new_numbers: set[int] = set()
    for number in newly_added:
        for r in press_one_more(number):
            if r not in possible_numbers:
                new_new_numbers.add(r)
    possible_numbers.update(new_new_numbers)
    newly_added = new_new_numbers
    if test:
        print(f'new: {len(new_new_numbers)} (total: {len(possible_numbers)})')

part2_time = time.perf_counter() - part2_start
print(f'{prefix}[2026_day{day}] part 2: {sum(possible_numbers)}')
print(f"Took {part2_time:.6f} seconds")

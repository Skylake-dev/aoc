import argparse
import time
from typing import Callable, NamedTuple
from enum import Enum, auto

parser = argparse.ArgumentParser()
parser.add_argument("--test", action="store_true", help="Enable test mode")
args = parser.parse_args()

test = args.test
day = 11  # current day

if test:
    filename = f"./inputs/{day}_test.txt"
    prefix = "[test]"
else:
    filename = f"./inputs/{day}.txt"
    prefix = ""

with open(filename, "r") as f:
    # all non empty lines already trimmed
    data = [line.strip() for line in f if line.strip()]


#### helpers
class IType(Enum):
    SUB = auto()
    ADD = auto()


class CType(Enum):
    GT = auto()
    LT = auto()
    UN = auto()


class Operation(NamedTuple):
    itype: IType
    value: int


class Condition(NamedTuple):
    ctype: CType
    threshold: int
    check: Callable[[int], bool]


class Instruction(NamedTuple):
    condition: Condition
    operation: Operation


def run_instruction(acc: int, instr: Instruction) -> int:
    if instr.condition.check(acc):
        if instr.operation.itype == IType.ADD:
            return acc + instr.operation.value
        return instr.operation.value - acc
    # unchanged if condition is false
    return acc


# not used but the logic is the same
def run_reverse(out_acc: int, instr: Instruction) -> set[int]:
    # acc is now the output of the current instruction
    # i need to determine the input, taking care of checking
    # if the condition was satisfied
    in_acc = run_reverse_unchecked(out_acc, instr)
    # now check if i need to return the value based on the condition
    # (first branch is trivially taken for non conditional instructions)
    possible_inputs: set[int] = set()
    if instr.condition.check(in_acc):
        # i reversed the function and found that the input satisfied the
        # condition, so it's good
        possible_inputs.add(in_acc)
    if not instr.condition.check(out_acc):
        # the output value doesn't satisfy the condition, so it's possible
        # that it was propagated from the input unchanged
        possible_inputs.add(out_acc)
    return possible_inputs


def run_reverse_unchecked(out_acc: int, instr: Instruction) -> int:
    # single mapping since i skip the condition
    if instr.operation.itype == IType.ADD:
        in_acc = out_acc - instr.operation.value
    else:
        in_acc = instr.operation.value - out_acc
    return in_acc


def parse_input(data: list[str]) -> list[Instruction]:
    program: list[Instruction] = []
    for line in data:
        parts = line.split()
        # this is valid for all instructions
        if parts[3] == "+":
            itype = IType.ADD
            value = int(parts[4])
        else:
            itype = IType.SUB
            value = int(parts[2])
        # conditional instructions are longer
        if len(parts) > 5:
            threshold = int(parts[-1])
            if parts[-2] == "<":
                check = lambda x, thr=threshold: x < thr
                ctype = CType.LT
            else:
                check = lambda x, thr=threshold: x > thr
                ctype = CType.GT
            cond = Condition(ctype, threshold, check)
        else:
            # no condition, run always (threshold doesn't matter)
            cond = Condition(CType.UN, 0, lambda x: True)
        program.append(Instruction(cond, Operation(itype, value)))
    return program


# part 1
part1_start = time.perf_counter()

# this should be easy
program = parse_input(data)
acc = 2026

for instr in program:
    acc = run_instruction(acc, instr)

part1_time = time.perf_counter() - part1_start
print(f"{prefix}[2026_day{day}] part 1: {acc}")
print(f"Took {part1_time:.6f} seconds")

# part 2
part2_start = time.perf_counter()
# run the program in reverse
# - non conditional instruction can only have 1 value going in that satisfies the output
# - conditional instruction can have up to 2 values going in to satisfy the output (one for each branch)
# running like this means that for each conditional instruction i could double the numbers
# to be checked --> 2**N_cond --> unfeasible on my input (84 conditionals)
# but it is not always the case that a conditional doubles values because if i reverse the function
# i could get an input that doesn't satisfy the condition, ending that path, so hopefully it should run
### A FEW HOURS LATER...
# ok this works only on the test, the actual input it too big (i had 30M possiblities around halfway thorugh)
# what i notice is that the possible numbers seem to form contiguous ranges so i should probably work
# on range of numbers instead of each single input, then the condition would split the range in two
# i need to rework the input parsing to save the threshold for each condition instead of embedding it
# into a lambda (i'll keep tha lambda for convenience)

# track partial results propagated up, pruning impossible ones along the way
# save them as ranges of (first, last), disjoint by construction
prev_step_output: set[tuple[int, int]] = set([(2026, 2026)])
for i, instr in enumerate(reversed(program)):
    possible_inputs: set[tuple[int, int]] = set()
    temp_shifts: set[tuple[int, int]] = set()
    # first shift all the ranges, regardless of the condition
    # note that if i input disjoint ranges they stay disjoint (all shift same amount)
    for start, end in prev_step_output:
        # note that since numbers can be negative the order maybe reversed
        a = run_reverse_unchecked(start, instr)
        b = run_reverse_unchecked(end, instr)
        temp_shifts.add((min(a, b), max(a, b)))
    # for unconditional instrruction, that is it
    # for conditional instructions, need to cut the returned range according to the threshold
    # and condition type (prev_step_output has original ranges, use that when cond is false)
    if instr.condition.ctype != CType.UN:
        for sin, ein in temp_shifts:
            # check whether the new range is completely inside the condition and add it to possible inputs
            if (
                instr.condition.ctype is CType.GT and sin > instr.condition.threshold
            ) or (
                instr.condition.ctype is CType.LT and ein < instr.condition.threshold
            ):
                possible_inputs.add((sin, ein))
            # not completely inside, check if it is partially inside and cut it accordingly
            elif (
                instr.condition.ctype is CType.GT
                and sin <= instr.condition.threshold
                and ein > instr.condition.threshold
            ):
                possible_inputs.add(
                    (instr.condition.threshold + 1, ein)
                )  # GT --> first valid is thresh+1
            elif (
                instr.condition.ctype is CType.LT
                and sin < instr.condition.threshold
                and ein >= instr.condition.threshold
            ):
                possible_inputs.add(
                    (sin, instr.condition.threshold - 1)
                )  # LT --> last valid is thresh-1
            # here (sin, ein) is completely outside of the condition, do not discard it
        # the next thing to consider is to check if the output that i started from could be
        # generated from the conditional instruction as a simple propagation of the input when
        # the condition was false
        for sout, eout in prev_step_output:
            # remember to check the condition negated so GT --> LE and LT --> GE
            # range is false for the whole condition of the instruction
            if (
                instr.condition.ctype is CType.GT and eout <= instr.condition.threshold
            ) or (
                instr.condition.ctype is CType.LT and sout >= instr.condition.threshold
            ):
                possible_inputs.add((sout, eout))
            # partially inside
            elif (
                instr.condition.ctype is CType.GT
                and sout <= instr.condition.threshold
                and eout > instr.condition.threshold
            ):
                possible_inputs.add((sout, instr.condition.threshold))
            elif (
                instr.condition.ctype is CType.LT
                and sout < instr.condition.threshold
                and eout >= instr.condition.threshold
            ):
                possible_inputs.add((instr.condition.threshold, eout))
            # outside, do not add anything
        # now merge the added ranges
        temp = sorted(possible_inputs)
        # start from first and either modify the current range or
        # add one more
        # since they are sorted this should work
        merged_inputs = [temp[0]]
        for start, end in temp[1:]:
            prev_start, prev_end = merged_inputs[-1]
            if start <= prev_end + 1:  # here +1 since last is last not last+1
                # inside old range, update
                merged_inputs[-1] = (prev_start, max(prev_end, end))
            else:
                # disjoint, new range
                merged_inputs.append((start, end))
        possible_inputs = set(merged_inputs)

    else:
        # unconditional, shifts are already the possible_input
        possible_inputs = temp_shifts
    prev_step_output = possible_inputs

# now sum all ranges
inputs = 0
for start, end in prev_step_output:
    inputs += end - start + 1

part2_time = time.perf_counter() - part2_start
print(f"{prefix}[2026_day{day}] part 2: {inputs}")
print(f"Took {part2_time:.6f} seconds")

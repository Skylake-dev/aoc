import argparse
import time
from typing import NamedTuple

parser = argparse.ArgumentParser()
parser.add_argument("--test", action="store_true", help="Enable test mode")
args = parser.parse_args()

test = args.test
day = 9  # current day

if test:
    filename = f"./inputs/{day}_test.txt"
    prefix = "[test]"
else:
    filename = f"./inputs/{day}.txt"
    prefix = ""

with open(filename, "r") as f:
    # all non empty lines already trimmed
    data = [line.strip() for line in f if line.strip()]

# helpers


class Point(NamedTuple):
    x: int
    y: int

    def __str__(self) -> str:
        return f"{self.x},{self.y}"


def parse_input(data: list[str]) -> list[list[str]]:
    # needed because string is immutable
    board: list[list[str]] = []
    for i, line in enumerate(data):
        board.append([])
        for c in line:
            board[i].append(c)
    return board


def up_c(cell: Point) -> Point | None:
    x = cell[0] - 1
    y = cell[1]
    if x < 0:
        return None
    return Point(x, y)


def down_c(cell: Point) -> Point | None:
    x = cell[0] + 1
    y = cell[1]
    if x < 0:
        return None
    return Point(x, y)


def left_c(cell: Point) -> Point | None:
    x = cell[0]
    y = cell[1] - 1
    if y < 0:
        return None
    return Point(x, y)


def right_c(cell: Point) -> Point | None:
    x = cell[0]
    y = cell[1] + 1
    if y < 0:
        return None
    return Point(x, y)


# shorthands
UR = "L"
UL = "J"
DR = "F"
DL = "7"
UD = "|"
LR = "-"
BLOCK = "#"
UNK = "."

print_times: dict[str, int] = {
    UR: 11,
    UL: 13,
    DR: 5,
    DL: 7,
    UD: 2,
    LR: 3,
    # use zero for the unprintable
    BLOCK: 0,
    UNK: 0,
}


# each condition check presence first, then the possible connections
def goes_up(p: str | None) -> bool:
    return p is not None and p in (UD, UL, UR)


def goes_down(p: str | None) -> bool:
    return p is not None and p in (UD, DL, DR)


def goes_left(p: str | None) -> bool:
    return p is not None and p in (LR, UL, DL)


def goes_right(p: str | None) -> bool:
    return p is not None and p in (LR, UR, DR)


def known(p: str | None) -> bool:
    return p is not None and p != UNK


def block(p: str | None) -> bool:
    return p is not None and p == BLOCK


def compute_print_time(board: list[list[str]]) -> int:
    print_time = 0
    for x in range(len(board)):
        for y in range(len(board[0])):
            print_time += print_times[board[x][y]] * (1 + x + 1000 * y)
    return print_time


# part 1
part1_start = time.perf_counter()

# parse input
board = parse_input(data)
n_rows = len(board)
n_cols = len(board[0])  # all rows same len

# first place the corners, if not blocked
if board[0][0] != BLOCK:
    board[0][0] = DR
if board[0][n_cols - 1] != BLOCK:
    board[0][n_cols - 1] = DL
if board[n_rows - 1][0] != BLOCK:
    board[n_rows - 1][0] = UR
if board[n_rows - 1][n_cols - 1] != BLOCK:
    board[n_rows - 1][n_cols - 1] = UL
# precompute the list of unknown cells
unknown_cells: list[Point] = [
    Point(x, y) for x in range(n_rows) for y in range(n_cols) if board[x][y] == UNK
]
# place known tiles until no change
changed = True
while changed:
    changed = False
    to_remove: list[int] = []
    for i, cell in enumerate(unknown_cells):
        # check all possible combinations of neighbors
        u, d, l, r = up_c(cell), down_c(cell), left_c(cell), right_c(cell)
        # shorthands for neighbor contents, if present and in bounds
        nu = board[u.x][u.y] if u and u.x < n_rows and u.y < n_cols else None
        nd = board[d.x][d.y] if d and d.x < n_rows and d.y < n_cols else None
        nl = board[l.x][l.y] if l and l.x < n_rows and l.y < n_cols else None
        nr = board[r.x][r.y] if r and r.x < n_rows and r.y < n_cols else None
        # here i save the replacement cell if needed
        # i assume only one possibility is correct so the order of checking doesn't matter
        # and that all unknown position could be filled if more info where given
        new: str | None = None
        if goes_down(nu):
            # up has a connection going down, check neighbors
            if goes_up(nd):
                # down has a connection going up, use straight line
                new = UD  # matched up and down --> UD
            elif goes_left(nr):
                # right neighbor goes left, connect to up
                new = UR  # matched up and right --> UR
            elif goes_right(nl):
                # left neighbor goes right, connect to up
                new = UL  # matched up and left --> UL
            # handle also "forced" placements, where i only know that there is an up connection
            # but none of the other neighbor connect
            elif (not nd or known(nd)) and (not nl or known(nl)) and nr:
                # down and left are unconnectable, out of bounds or blocked, either way they cannot
                # connect here, forced to go right if right is in bounds
                new = UR
            elif (not nd or known(nd)) and (not nr or known(nr)) and nl:
                # same logic as above
                new = UL
            elif (not nl or known(nl)) and (not nr or known(nr)) and nd:
                # same logic as above
                new = UD
        elif goes_right(nl):
            # here i know that there are no connections going up, still need to check if known or not
            if goes_up(nd):
                new = DL
            elif goes_left(nr):
                new = LR
            # handle forced placements
            elif (not nd or known(nd)) and (not nu or known(nu)) and nr:
                # same logic as other forced placements here
                new = LR
            elif (not nr or known(nr)) and (not nd or known(nd)) and nu:
                new = UL
            elif (not nr or known(nr)) and (not nu or known(nu)) and nd:
                new = DL
        elif goes_up(nd):
            # no direct connections up or left but they can still exist
            if goes_left(nr):
                new = DR
            # forced placements
            elif (not nl or known(nl)) and (not nr or known(nr)) and nu:
                new = UD
            elif (not nl or known(nl)) and (not nu or known(nu)) and nr:
                new = DR
            elif (not nr or known(nr)) and (not nu or known(nu)) and nl:
                new = DL
        elif goes_left(nr):
            # no direct connections to other directions, only forced placements possible
            if (not nu or known(nu)) and (not nd or known(nd)) and nl:
                new = LR
            elif (not nu or known(nu)) and (not nl or known(nl)) and nd:
                new = DR
            elif (not nl or known(nl)) and (not nd or known(nd)) and nu:
                new = UR
        # the other cases i have to handle are forced placements with no known connection
        # one case for each possibility
        elif (not nu or known(nu)) and (not nl or known(nl)) and nd and nr:
            # up and left are unconnectable, blocked or out of bounds, can only connect down right
            # other cases are similar
            new = DR
        elif (not nu or known(nu)) and (not nr or known(nr)) and nd and nl:
            new = DL
        elif (not nd or known(nd)) and (not nl or known(nl)) and nu and nr:
            new = UR
        elif (not nd or known(nd)) and (not nr or known(nr)) and nu and nl:
            new = UL
        elif (not nu or known(nu)) and (not nd or known(nd)) and nl and nr:
            new = LR
        elif (not nl or known(nl)) and (not nr or known(nr)) and nu and nd:
            new = UD
        # if something was determined, add it to the board
        if new:
            if test:
                print(f"placing {new} at ({cell.x},{cell.y})")
            board[cell.x][cell.y] = new
            to_remove.append(i)
    # if i have items to remove, set flag and remove them
    if to_remove:
        if test:
            print("cells have been updated, continue")
        changed = True
        to_remove.sort(reverse=True)
        for i in to_remove:
            unknown_cells.pop(i)
    elif test:
        print("no more changes")

# all tiles have been added, compute print time
print_time = compute_print_time(board)
if test:
    with open("board.txt", "w") as f:
        lines = ["".join(line) + "\n" for line in board]
        f.writelines(lines)


part1_time = time.perf_counter() - part1_start
print(f"{prefix}[2026_day{day}] part 1: {print_time}")
print(f"Took {part1_time:.6f} seconds")

# part 2
part2_start = time.perf_counter()

part2_time = time.perf_counter() - part2_start
print(f"{prefix}[2026_day{day}] part 2: {day}")
print(f"Took {part2_time:.6f} seconds")

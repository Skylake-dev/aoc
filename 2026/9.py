import argparse
import time
from typing import NamedTuple, Callable
from enum import Enum, auto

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

# available tiles to use
possible_tiles: list[str] = [UR, UL, DR, DL, UD, LR]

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


class Direction(Enum):
    U = auto()
    D = auto()
    L = auto()
    R = auto()


U = Direction.U
D = Direction.D
L = Direction.L
R = Direction.R

# helper to determine which connections are possible from a cell
cell_direction: dict[str, list[Direction]] = {
    UR: [U, R],
    UL: [U, L],
    DR: [D, R],
    DL: [D, L],
    UD: [U, D],
    LR: [L, R],
}

# find opposing directions, used to check  connections
opposite: dict[Direction, Direction] = {U: D, D: U, L: R, R: L}

# find all cells that can connect in this direction
can_connect_to: dict[Direction, list[str]] = {
    U: [DR, DL, UD],  # all cells that contain down can connect to up
    D: [UR, UL, UD],  # same logic
    L: [UR, DR, LR],
    R: [UL, DL, LR],
}

# get coords of neighbor for a given direction
neighbor_coord_funcs: dict[Direction, Callable[[Point], Point | None]] = {
    U: up_c,
    D: down_c,
    L: left_c,
    R: right_c,
}


# return the content of the neighbors
def get_neighbors_content(
    board: list[list[str]], cell: Point
) -> tuple[str | None, str | None, str | None, str | None]:
    n_rows = len(board)
    n_cols = len(board[0])  # all rows same len
    u, d, l, r = up_c(cell), down_c(cell), left_c(cell), right_c(cell)
    # shorthands for neighbor contents, if present and in bounds
    nu = board[u.x][u.y] if u and u.x < n_rows and u.y < n_cols else None
    nd = board[d.x][d.y] if d and d.x < n_rows and d.y < n_cols else None
    nl = board[l.x][l.y] if l and l.x < n_rows and l.y < n_cols else None
    nr = board[r.x][r.y] if r and r.x < n_rows and r.y < n_cols else None
    return nu, nd, nl, nr


# return whether this tile can be placed here with the current neighbors
# also when one neighbor is UNK then i can place a tile pointing to it
def tile_valid(
    tile: str, neighbors: tuple[str | None, str | None, str | None, str | None]
) -> bool:
    nu, nd, nl, nr = neighbors
    n = {U: nu, D: nd, L: nl, R: nr}
    # check all directions of the current tile, if no match the tile is invalid
    for dir in Direction:
        if not n[dir]:
            # this direction is out of bounds so if the the tile points to it
            # we must discard it
            if dir in cell_direction[tile]:
                return False
        elif dir in cell_direction[tile]:
            # this tiles points to that direction, so the neighbor in that direction
            # must be connecting back to this, if it's not reject tile
            # if the neighbor is still unknown, then we can accept the tile
            if (
                n[dir] is not None
                and known(n[dir])
                and n[dir] not in can_connect_to[dir]
            ):
                return False
        else:
            # this tile doesn't point to that direction, if the neighbor points to it
            # then we need to reject the tile (if neighbor is known)
            if n[dir] is not None and known(n[dir]) and n[dir] in can_connect_to[dir]:
                return False
    return True


# exit condition for my search
def is_loop(board: list[list[str]]) -> bool:
    # start from a random cell and follow all connections, if i see all cells then its ok
    to_visit: set[Point] = set(
        [
            Point(x, y)
            for x in range(len(board))
            for y in range(len(board[0]))
            if board[x][y] != BLOCK
        ]
    )
    visited: set[Point] = set()
    # track cells that needs to be explored
    stack: list[Point] = [next(iter(to_visit))]  # cannot subscript a set
    while stack:
        c = stack.pop()
        # check each point only once
        if c in visited:
            continue
        visited.add(c)
        # check connected cells
        for dir in cell_direction[board[c.x][c.y]]:
            neighbor = neighbor_coord_funcs[dir](c)
            # neighbor exists, check that it is connected
            if (
                neighbor is not None
                and board[neighbor.x][neighbor.y] in can_connect_to[dir]
            ):
                # add to stack if already checked
                if neighbor not in visited:
                    stack.append(neighbor)
            else:
                # early exit, connection broken
                return False

    return len(visited) == len(to_visit)


# i need an ealry reject function, build a board with possible tiles and check if it is a loop
# after every insertion, same to is_loop but checks that the reamining possibilites can still form a loop
def could_be_loop(board: list[list[str]]) -> bool:
    # start from a random cell and follow all connections, if i see all cells then its ok
    to_visit: set[Point] = set(
        [
            Point(x, y)
            for x in range(len(board))
            for y in range(len(board[0]))
            if board[x][y] != BLOCK
        ]
    )
    # track the possiblities
    possibilities: dict[Point, list[str]] = {}
    for c in to_visit:
        content = board[c.x][c.y]
        # for known cells, no problem
        # for unknwon cells save all possibilites
        if known(content):
            possibilities[c] = [content]
        else:
            possibilities[c] = [
                v
                for v in possible_tiles
                if tile_valid(
                    v,
                    get_neighbors_content(board, c),
                )
            ]
        # early exit: if the cell has no valid choice it means it could never loop
        if not possibilities[c]:
            return False
    visited: set[Point] = set()
    # track cells that needs to be explored
    stack: list[Point] = [next(iter(to_visit))]  # cannot subscript a set
    while stack:
        c = stack.pop()
        for direction, neighbor_func in neighbor_coord_funcs.items():
            neig = neighbor_func(c)
            if neig not in possibilities or neig in visited:
                continue
            # check if any of the possible cells can be connected to the current
            # and viceversa
            back = opposite[direction]
            can_leave = any(
                direction in cell_direction[tile] for tile in possibilities[c]
            )
            can_enter = any(
                back in cell_direction[tile] for tile in possibilities[neig]
            )
            if can_leave and can_enter:
                visited.add(neig)
                stack.append(neig)

    while stack:
        c = stack.pop()
        # check each point only once
        if c in visited:
            continue
        # check all neighbors if they are present
        for dir in Direction:
            neig = neighbor_coord_funcs[dir](c)
            if neig not in possibilities or neig in visited:
                # not present or already seen, skip
                continue
            # check if any of the possible cells can be connected to the current
            # and viceversa
            if any(dir in cell_direction[tile] for tile in possibilities[c]) and any(
                opposite[dir] in cell_direction[tile]
                for tile in possibilities[neig]  # type: ignore
            ):
                visited.add(neig)  # type: ignore
                stack.append(neig)  # type: ignore

    return len(visited) == len(to_visit)


# return the index of the cell with the shortest possible valid tiles
def get_next_cell(
    board: list[list[str]], unknown_cells: list[Point]
) -> tuple[Point | None, list[str]]:
    cell: Point | None = None
    shortest: list[str] = []
    for c in unknown_cells:
        # when testing a configuration i could have changed this
        if board[c.x][c.y] != UNK:
            continue
        available_tiles = [
            v
            for v in possible_tiles
            if tile_valid(
                v,
                get_neighbors_content(board, c),
            )
        ]
        if not available_tiles:
            # i found a cell with no candidates tiles
            # it's either a dead end or the last cell found
            return c, []
        if not shortest or len(available_tiles) < len(shortest):
            # update the best estimate now
            cell = c
            shortest = available_tiles
    return cell, shortest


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
        # this can probably be done in a smarter way but too late
        nu, nd, nl, nr = get_neighbors_content(board, cell)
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


# iterate over the whole board and try to guess tiles until all have been guessed
# if no choice can be made backtrack (depth first attempts)
# use a stack to track tried cells
# for a cell to be valid i need to ensure
# - it doesn't lead off the board
# - it doesn't lead into a block
# - if a neighbor points towards it, then it must also point towards it
# - if a neighbor doesn't point towards it, then it must also not point towards it
# i can start from the list of unknown from before
# the stack needs to save: current cell, tried possibilities for that cell
# to store that i save the list with the current index up to which it has been tested
stack: list[tuple[int, list[str], int]] = []
# initialize the stack with the first cell
cell, tiles = get_next_cell(board, unknown_cells)
assert cell is not None
cell_idx = unknown_cells.index(cell)
stack.append(
    (
        cell_idx,  # save only the index
        tiles,
        0,
    )
)
# go on until all elements have been popped
it = 0
while stack:
    # exit condition, all cells have been tried and it's a loop
    if len(stack) >= len(unknown_cells):
        if is_loop(board):
            print("loop")
            break
        else:
            print("no loop")
    cell_idx, tiles, idx = stack[-1]
    cell = unknown_cells[cell_idx]
    if test:
        print("stack element", cell, tiles, idx)
    # if no tiles are valid it means that i am stuck
    # i need to pop until i have another tile to try
    # remember to restore cells when popping
    while idx >= len(tiles):
        board[cell.x][cell.y] = UNK
        stack.pop()
        cell_idx, tiles, idx = stack[-1]
        cell = unknown_cells[cell_idx]
    # now i know that tiles and idx are valid
    # try one change on the board
    board[cell.x][cell.y] = tiles[idx]
    # update the stack, i have 2 cases
    # - there are still tiles to be tried for this cell -> update element
    # - no more tiles for this cell -> new stack element
    idx += 1
    # update current stack element and add new
    stack[-1] = (cell_idx, tiles, idx)
    # another optmization, if reamining tiles cannot form a loop, exit
    if not could_be_loop(board):
        continue
    # trying cells in order is too slow, as next cell choose the one with
    # the fewest possible choices so in theory if a cell is already unsolvable
    # i can backtrack immediately
    next_cell, tiles = get_next_cell(board, unknown_cells)
    if not next_cell:
        # if i didn't assign all i need to backtrack
        # this is a bit of a hack, but assign stack with empty data so that next iteration
        # will pop elements
        stack.append((cell_idx, [], 0))
    else:
        next_cell_idx = unknown_cells.index(next_cell)
        if next_cell_idx < len(unknown_cells):
            stack.append(
                (
                    next_cell_idx,
                    tiles,
                    0,
                )
            )
    if test:
        print(
            f"iteration {it} done: stack size = {len(stack)} (total unfilled: {len(unknown_cells)})"
        )
        # print(stack)
    it += 1


print_time = compute_print_time(board)


part2_time = time.perf_counter() - part2_start
print(f"{prefix}[2026_day{day}] part 2: {print_time}")
print(f"Took {part2_time:.6f} seconds")

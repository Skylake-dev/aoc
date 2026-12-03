from collections import Counter
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--test", action="store_true", help="Enable test mode")
args = parser.parse_args()

test = args.test

if test:
    filename = './inputs/3_test.txt'
else:
    filename = './inputs/3.txt'

with open(filename, 'r') as f:
    data = f.readlines()

# for each row memorize the position of the # characters
positions: list[list[int]] = []
for row in data:
    positions.append([i for i, c in enumerate(row) if c == "#"])

# for each pair of # in each row check if there is a pair at the same positions in the
# row at the correct distance to make a square
squares = 0
for i, row in enumerate(positions):
    for j, c1 in enumerate(row):
        for c2 in row[j+1:]:
            # it's a square so just check the row at i+(c2-c1)
            if i+c2-c1 < len(positions):
                row2 = positions[i+c2-c1]
                if c1 in row2 and c2 in row2:
                    squares += 1

print(f'[2026_day3] part 1: {squares}')

# for each # in a row, check all others in that row for positions at a higher index
# then check the two rows at the correct distance

rotated_squares = 0
for r1i, row1 in enumerate(positions):
    for j, c1 in enumerate(row1):
        for offset, row2 in enumerate(positions[r1i+1:]):
            for c2 in row2:
                if c2 > c1:
                    # fetch the two other rows and check if the position aligns
                    # c1 should match in row r1i + (c2-c1) to point at c1 - (r2i+1)
                    # c2 should match in row r2i + (c2-c1) to point at c2 - (r2i+1)
                    try:
                        if c1 - (offset+1) in positions[r1i + (c2-c1)] and c2 - (offset+1) in positions[r1i + offset + 1 + (c2-c1)]:
                            rotated_squares += 1
                    except IndexError:
                        continue

# add non rotated to get total
print(f'[2026_day3] part 2: {rotated_squares + squares}')

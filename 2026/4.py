import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--test", action="store_true", help="Enable test mode")
args = parser.parse_args()

test = args.test

if test:
    filename = './inputs/4_test.txt'
    prefix = '[test]'
else:
    filename = './inputs/4.txt'
    prefix = ''


with open(filename, 'r') as f:
    # all non empty lines already trimmed
    data = [line.strip() for line in f if line.strip()]


def build_pattern_of_len(barcode: str, l: int) -> int:
    # construct a possible pattern keeping track of the constraints
    # since it repeats, i divide in chunks of len l and check that characters are coherent
    # i.e. each of the same position in the chunk are all the same character (? matches all)
    pattern: list[str] = ['?']*l  # start by acceping all chars
    conflict = False
    for curr_char_idx in range(l):
        # curr_char_idx is the index of the character in each chunk
        chunk = 0
        while (chunk*l + curr_char_idx < len(barcode)):
            char_to_check = barcode[chunk*l + curr_char_idx]
            if char_to_check != '?':
                # if pattern is still undetermined, use this char
                # otherwise there is a conflict, we need to increase len
                if pattern[curr_char_idx] == '?':
                    pattern[curr_char_idx] = char_to_check
                elif pattern[curr_char_idx] != char_to_check:
                    conflict = True
                    break
            chunk += 1
        if conflict:
            break
    # reaching here with no conflict means that i have a pattern, count it
    if not conflict:
        if test:
            print(
                f'found pattern "{''.join(pattern)}" for barcode "{barcode}"')
        return len(pattern)
    else:
        # no pattern at this len
        return -1


def pattern_finder(barcode: str) -> int:
    # get unique characters, the only ones needed for the pattern
    charset = set(barcode)
    # remove ?, if no character remeain then the pattern was all ?, so 1 instruction
    if '?' in charset:
        charset.remove('?')
    if len(charset) == 0:
        return 1
    # test only valid combinations
    # pattern len can be only from len(charset) to len(barcode)
    for l in range(len(charset), len(barcode)+1):
        pattern_len = build_pattern_of_len(barcode, l)
        if pattern_len > 0:
            return pattern_len
    raise RuntimeError(f'no pattern found for {barcode}')


total_instructions = 0
for barcode in data:
    total_instructions += pattern_finder(barcode)

print(f'{prefix}[2026_day4] part 1: {total_instructions}')


huge_code = ''.join(data)
total_instructions = pattern_finder(huge_code)

print(f'{prefix}[2026_day4] part 2: {total_instructions}')

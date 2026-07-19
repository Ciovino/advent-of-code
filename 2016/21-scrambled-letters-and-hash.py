# ---------------------------------------------------------------------
# Advent of Code 2016 - Day 21 - Scrambled Letters And Hash
# Problem: See ./2016/21-scrambled-letters-and-hash-description.md for full details
# Author: Ciovino
# Template Version: v2.0
# ---------------------------------------------------------------------
import os
import argparse
import time

# Useful imports
import re
from collections import defaultdict, Counter, deque
from itertools import combinations, permutations, product
from math import gcd, lcm, ceil, floor

INPUT_FILE = os.path.join('data', '2016-21.in')
TEST_FILE = os.path.join('data', 'test.in')
VERBOSE = False

def log(*args, **kwargs):
    if VERBOSE: # Print only if VERBOSE is enabled
        print(*args, **kwargs)

def get_args() -> dict:
    parser = argparse.ArgumentParser(description="Solution script for 21/2016 Advent of Code.")
    parser.add_argument('-t', '--test', action='store_true',  help=f"Run the script using the test file ({TEST_FILE})")
    parser.add_argument('-v', '--verbose', action='store_true', help="Enable verbose output.")
    return parser.parse_args()

def find_numbers(text):
    return [int(n) for n in re.findall(r'-?\d+', text)]

def parse_input(file_name):
    moves: list[tuple[str, tuple[str | int]]] = []
    with open(file_name, 'r') as f:
        for line in f:
            line = line.strip().split()

            match line[0]:
                case 'swap':
                    if line[1] == 'position': # swap position X with position Y
                        moves.append(('swap-p', (int(line[2]), int(line[-1]))))
                    elif line[1] == 'letter': # swap letter X with letter Y
                        moves.append(('swap-l', (line[2], line[-1])))
                case 'rotate':
                    if line[1] == 'based': # rotate based on position of letter X
                        moves.append(('rotate-b', (line[-1], )))
                    elif line[1] == 'right' or line[1] == 'left': # rotate right/left X steps
                        command = f'rotate-{line[1][0]}' # rotate-r or rotate-l
                        moves.append((command, (int(line[2]), )))
                case 'reverse': # reverse positions X through Y
                    moves.append(('reverse', (int(line[2]), int(line[-1]))))
                case 'move': # move position X to position Y
                    moves.append(('move', (int(line[2]), int(line[-1]))))
                case _:
                    raise ValueError(f"Unknown move {line[0]} [{' '.join(line)}]")
    return moves

# --- SOLVE ---
def scramble(state: list[str], move: str, args: tuple[int | str]):
    match move:
        case 'swap-p': # letter at position X is swapped with letter at position Y
            state[args[0]], state[args[1]] = state[args[1]], state[args[0]]
        case 'swap-l': # letter X and Y are swapped
            indices = state.index(args[0]), state.index(args[1])
            state[indices[0]], state[indices[1]] = state[indices[1]], state[indices[0]]
        case 'rotate-b':
            idx = state.index(args[0])
            rotation = 1 + idx + (1 * (idx >= 4))

            new_state = [state[(i - rotation) % len(state)] for i in range(len(state))]
            state = new_state
        case 'rotate-r' | 'rotate-l':
            rotation = args[0]
            if move == 'rotate-l': rotation = -rotation

            new_state = [state[(i - rotation) % len(state)] for i in range(len(state))]
            state = new_state
        case 'reverse':
            new_state = []
            for i in range(args[0]): new_state.append(state[i])
            for i in range(args[0], args[1]+1): new_state.append(state[args[1] - (i - args[0])])
            for i in range(args[1] + 1, len(state)): new_state.append(state[i])

            state = new_state
        case 'move':
            to_move = state[args[0]]
            state.remove(to_move)
            state.insert(args[1], to_move)
    return state

def unscramble(state: list[str], move: str, args: tuple[int | str]):
    match move:
        case 'swap-p': # letter at position X is swapped with letter at position Y
            state[args[0]], state[args[1]] = state[args[1]], state[args[0]]
        case 'swap-l': # letter X and Y are swapped
            indices = state.index(args[0]), state.index(args[1])
            state[indices[0]], state[indices[1]] = state[indices[1]], state[indices[0]]
        case 'rotate-b':
            idx = state.index(args[0])
            possible_rotation = {
                1: -1,
                3: -2,
                5: -3,
                7: -4,
                2: 2,
                4: 1,
                6: 0,
                0: 7
            }            
            rotation = possible_rotation[idx]

            new_state = [state[(i - rotation) % len(state)] for i in range(len(state))]
            state = new_state
        case 'rotate-r' | 'rotate-l':
            rotation = args[0]
            if move == 'rotate-r': rotation = -rotation

            new_state = [state[(i - rotation) % len(state)] for i in range(len(state))]
            state = new_state
        case 'reverse':
            new_state = []
            for i in range(args[0]): new_state.append(state[i])
            for i in range(args[0], args[1]+1): new_state.append(state[args[1] - (i - args[0])])
            for i in range(args[1] + 1, len(state)): new_state.append(state[i])

            state = new_state
        case 'move':
            to_move = state[args[1]]
            state.remove(to_move)
            state.insert(args[0], to_move)
    return state

def solve_part1(moves: list[str, tuple[str | int]]) -> str:
    """Solution for Part 1."""
    to_hash = list("abcdefgh")
    log(to_hash)

    for move, args in moves:
        to_hash = scramble(to_hash, move, args)
        log(to_hash, move, args)
    return ''.join(to_hash)

def solve_part2(moves: list[str, tuple[str | int]]) -> str:
    """Solution for Part 2."""
    to_hash = list("fbgdceah")
    log(to_hash)

    moves.reverse()
    for move, args in moves:
        to_hash = unscramble(to_hash, move, args)
        log(to_hash, move, args)
    return ''.join(to_hash)

if __name__ == '__main__':
    args = get_args()
    if args.test:
        if not os.path.exists(TEST_FILE):
            print(f"ERROR: Test file '{TEST_FILE}' not found.")
            exit(1)
        use_file = TEST_FILE
    else:
        use_file = INPUT_FILE
    VERBOSE = args.verbose
    
    # Parsing
    start_time = time.time()
    data = parse_input(use_file)
    log(f"Input parsed in {time.time()-start_time:.4f}s")
    
    # Part 1
    start_time = time.time()
    sol1 = solve_part1(data)
    log(f"Part 1: {sol1}, took {time.time()-start_time:.4f}s")
    
    # Part 2
    start_time = time.time()
    sol2 = solve_part2(data)
    log(f"Part 2: {sol2}, took {time.time()-start_time:.4f}s")

    # --- PRINT SOLUTIONS ---
    print(f"AOC_SOL_1={sol1}")
    print(f"AOC_SOL_2={sol2}")

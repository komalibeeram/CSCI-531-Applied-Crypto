#!/usr/bin/env python3

import sys
import hashlib
import json


def sha256(data):
    return hashlib.sha256(data.encode('utf-8')).hexdigest()

def build_merkle_tree(data_list):
    levels = []
    current = [sha256(x) for x in data_list]
    levels.append(current)

    while len(current) > 1:
        if len(current) % 2 != 0:
            current.append(current[-1])

        next_level = []
        for i in range(0, len(current), 2):
            combined = current[i] + current[i+1]
            next_level.append(sha256(combined))

        levels.append(next_level)
        current = next_level

    return levels

def is_prefix(old, new):
    return old == new[:len(old)]

def largest_power_of_two_less_than(n):
    p = 1
    while p * 2 < n:
        p *= 2
    return p


def consistency_proof(old_levels, new_levels, m, n):
    proof = []

    index = m - 1

    for i in range(len(new_levels) - 1):   # skip root
        level = new_levels[i]
        level_copy = level[:]

        # handle odd duplication safely
        if len(level_copy) % 2 != 0:
            level_copy.append(level_copy[-1])

        sibling = index ^ 1

        # only add if it's part of NEW extension
        if sibling < len(level_copy):
            # avoid adding nodes that belong fully inside old tree
            if sibling >= m or index >= m:
                proof.append(level_copy[sibling])

        index = index // 2
        m = (m + 1) // 2   # shrink old tree boundary

    return proof

def save_trees(old_data, new_data, old_tree, new_tree):
    output = {
        "old_tree": {
            "leaves": old_data,
            "levels": old_tree
        },
        "new_tree": {
            "leaves": new_data,
            "levels": new_tree
        }
    }

    with open("merkle.trees", "w") as f:
        json.dump(output, f, indent=4)
def parse_two_lists(args):
    raw = " ".join(args)

    # split into two bracketed parts
    parts = []
    current = ""
    bracket_count = 0

    for ch in raw:
        if ch == '[':
            bracket_count += 1
        if ch == ']':
            bracket_count -= 1

        current += ch

        if bracket_count == 0 and current.strip():
            parts.append(current.strip())
            current = ""

    if len(parts) != 2:
        print("Error: Expected two bracketed lists")
        sys.exit(1)

    def parse_list(s):
        s = s.strip()[1:-1]  # remove [ ]
        return [x.strip() for x in s.split(",") if x.strip()]

    return parse_list(parts[0]), parse_list(parts[1])

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 checkconsistency.py [a, b] [a, b, c]")
        sys.exit(1)

    old_data, new_data = parse_two_lists(sys.argv[1:])

    old_tree = build_merkle_tree(old_data)
    new_tree = build_merkle_tree(new_data)

    save_trees(old_data, new_data, old_tree, new_tree)

    if old_data != new_data[:len(old_data)]:
        print("no")
        return

    proof = consistency_proof(old_tree, new_tree, len(old_data), len(new_data))

    old_root = old_tree[-1][0]
    new_root = new_tree[-1][0]

    full_proof = [old_root] + proof + [new_root]

    print("yes", full_proof)


if __name__ == "__main__":
    main()
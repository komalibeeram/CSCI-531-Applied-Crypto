#!/usr/bin/env python3

import sys
import hashlib
import json


# ---------- HASH FUNCTION ----------
def sha256(data):
    return hashlib.sha256(data.encode('utf-8')).hexdigest()


# ---------- BUILD MERKLE TREE ----------
def build_merkle_tree(data_list):
    tree = []

    # Step 1: hash leaves
    current_level = [sha256(x) for x in data_list]
    tree.append(current_level[:])   # store a copy

    # Step 2: build upward
    while len(current_level) > 1:
        next_level = []

        # work on a copy to avoid modifying original
        level_copy = current_level[:]

        # if odd, duplicate last (ONLY in copy)
        if len(level_copy) % 2 != 0:
            level_copy.append(level_copy[-1])

        # pairwise hashing
        for i in range(0, len(level_copy), 2):
            combined = level_copy[i] + level_copy[i + 1]
            parent_hash = sha256(combined)
            next_level.append(parent_hash)

        tree.append(next_level[:])   # store a copy
        current_level = next_level   # move up

    return tree


# ---------- WRITE OUTPUT ----------
def write_tree(tree, original_data):
    output = {
        "leaves": original_data,
        "levels": tree
    }

    with open("merkle.tree", "w") as f:
        json.dump(output, f, indent=4)


# ---------- MAIN ----------
def main():
    if len(sys.argv) < 2:
        print("Usage: python3 buildmtree.py [alice, bob, carlol, david]")
        sys.exit(1)

    # join all arguments into one string
    raw = " ".join(sys.argv[1:])

    # remove brackets
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        raw = raw[1:-1]
    else:
        print("Input must be in format: [a, b, c]")
        sys.exit(1)

    # split by comma
    data = [x.strip() for x in raw.split(",") if x.strip()]

    tree = build_merkle_tree(data)
    write_tree(tree, data)

    print("Merkle tree generated in 'merkle.tree'")


if __name__ == "__main__":
    main()
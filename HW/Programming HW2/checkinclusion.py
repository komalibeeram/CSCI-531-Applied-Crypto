#!/usr/bin/env python3

import sys
import json
import hashlib


def sha256(data):
    return hashlib.sha256(data.encode('utf-8')).hexdigest()


def load_tree():
    with open("merkle.tree", "r") as f:
        return json.load(f)


def find_proof(data, tree):
    leaves = tree["leaves"]
    levels = tree["levels"]

    if data not in leaves:
        return False, []

    # find index
    index = leaves.index(data)

    # hash the target
    current_hash = levels[0][index]

    proof = []


    for i in range(len(levels) - 1):
        level = levels[i]
        level_copy = level[:]   # safe copy

        if len(level_copy) % 2 != 0:
            level_copy.append(level_copy[-1])

        sibling_index = index ^ 1

        if sibling_index >= len(level_copy):
            sibling_hash = level_copy[index]
        else:
            sibling_hash = level_copy[sibling_index]

        proof.append(sibling_hash)

        # compute parent
        if index % 2 == 0:
            combined = current_hash + sibling_hash
        else:
            combined = sibling_hash + current_hash

        current_hash = sha256(combined)

        index = index // 2

    root = levels[-1][0]

    return current_hash == root, proof


def main():
    if len(sys.argv) != 2:
        print("Usage: ./checkinclusion.py <name>")
        sys.exit(1)

    data = sys.argv[1]

    tree = load_tree()

    exists, proof = find_proof(data, tree)

    if exists:
        print("yes", proof)
    else:
        print("no")


if __name__ == "__main__":
    main()
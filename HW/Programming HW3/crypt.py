#!/usr/bin/env python3

import base64
import json
import sys
import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

# ---------- MOD EXP ----------
def mod_exp(base, exp, mod):
    result = 1
    base = base % mod
    while exp > 0:
        if exp % 2 == 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp //= 2
    return result

# ---------- READ KEYS ----------
def read_pub(filename):
    with open(filename, 'r') as f:
        N = int(f.readline())
        e = int(f.readline())
    return N, e

def read_prv(filename):
    with open(filename, 'r') as f:
        N = int(f.readline())
        d = int(f.readline())
    return N, d

# ---------- ENCRYPT ----------
def encrypt(pubfile, infile, outfile):
    N, e = read_pub(pubfile)

    # Step 1: AES key
    K = os.urandom(16)

    # Step 2: AES encrypt
    with open(infile, 'rb') as f:
        data = f.read()

    data = pad(data, 16)
    cipher = AES.new(K, AES.MODE_ECB)
    ciphertext = cipher.encrypt(data)

    # Step 3: RSA encrypt key
    K_int = int.from_bytes(K, 'big')
    K_enc = mod_exp(K_int, e, N)

    # Step 4: convert to JSON format
    cipher_b64 = base64.b64encode(ciphertext).decode()

    output = {
        "key": str(K_enc),
        "data": cipher_b64
    }

    with open(outfile, "w") as f:
        json.dump(output, f, indent=2)

    print("Encryption complete")

# ---------- DECRYPT ----------
def decrypt(prvfile, infile, outfile):
    N, d = read_prv(prvfile)

    # Read JSON format
    with open(infile, "r") as f:
        data = json.load(f)

    K_enc = int(data["key"])
    ciphertext = base64.b64decode(data["data"])

    # RSA decrypt key
    K_int = mod_exp(K_enc, d, N)
    K = K_int.to_bytes(16, 'big')

    # AES decrypt
    cipher = AES.new(K, AES.MODE_ECB)
    plaintext = cipher.decrypt(ciphertext)
    plaintext = unpad(plaintext, 16)

    with open(outfile, 'wb') as f:
        f.write(plaintext)

    print("Decryption complete")

# ---------- MAIN ----------
def main():
    if len(sys.argv) != 5:
        print("Usage: ./crypt.py <-e/-d> <keyfile> <input> <output>")
        sys.exit(1)

    mode = sys.argv[1]
    keyfile = sys.argv[2]
    infile = sys.argv[3]
    outfile = sys.argv[4]

    if mode == "-e":
        encrypt(keyfile, infile, outfile)
    elif mode == "-d":
        decrypt(keyfile, infile, outfile)
    else:
        print("Invalid mode")

if __name__ == "__main__":
    main()
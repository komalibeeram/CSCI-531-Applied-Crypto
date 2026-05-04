import sys
import os
import random

# ---------- RANDOM NUMBER ----------
def get_random_bits(n):
    return int.from_bytes(os.urandom(n // 8), 'big')

# ---------- MODULAR EXPONENTIATION ----------
def mod_exp(base, exp, mod):
    result = 1
    base = base % mod
    while exp > 0:
        if exp % 2 == 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp //= 2
    return result

# ---------- MILLER-RABIN ----------
def is_prime(n, k=40):
    if n <= 3:
        return n == 2 or n == 3
    if n % 2 == 0:
        return False

    # write n-1 = d * 2^r
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1

    for _ in range(k):
        a = random.SystemRandom().randint(2, n - 2)
        x = mod_exp(a, d, n)

        if x == 1 or x == n - 1:
            continue

        for _ in range(r - 1):
            x = mod_exp(x, 2, n)
            if x == n - 1:
                break
        else:
            return False

    return True

# ---------- GENERATE PRIME ----------
def generate_prime(bits=512):
    while True:
        p = get_random_bits(bits)
        p |= (1 << bits - 1) | 1  # ensure odd and correct size
        if is_prime(p):
            return p

# ---------- EXTENDED EUCLIDEAN ----------
def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x1, y1 = egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1

def mod_inverse(e, phi):
    g, x, _ = egcd(e, phi)
    if g != 1:
        raise Exception("No modular inverse")
    return x % phi

# ---------- MAIN ----------
def main():
    if len(sys.argv) != 2:
        print("Usage: ./genkeys.py <username>")
        sys.exit(1)

    username = sys.argv[1]

    # Step 1: generate primes
    p = generate_prime(512)
    q = generate_prime(512)

    # Step 2: RSA params
    N = p * q
    phi = (p - 1) * (q - 1)
    e = 65537

    # Step 3: compute d
    d = mod_inverse(e, phi)

    # Step 4: save keys
    with open(f"{username}.pub", "w") as f:
        f.write(f"{N}\n{e}\n")

    with open(f"{username}.prv", "w") as f:
        f.write(f"{N}\n{d}\n")

    print(f"Keys generated for {username}")

if __name__ == "__main__":
    main()
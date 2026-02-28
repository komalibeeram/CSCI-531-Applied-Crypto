import sys

Nb = 4
Nk = 4
Nr = 10
BLOCK_SIZE = 16

# AES S-Box
S_BOX = [
99,124,119,123,242,107,111,197,48,1,103,43,254,215,171,118,
202,130,201,125,250,89,71,240,173,212,162,175,156,164,114,192,
183,253,147,38,54,63,247,204,52,165,229,241,113,216,49,21,
4,199,35,195,24,150,5,154,7,18,128,226,235,39,178,117,
9,131,44,26,27,110,90,160,82,59,214,179,41,227,47,132,
83,209,0,237,32,252,177,91,106,203,190,57,74,76,88,207,
208,239,170,251,67,77,51,133,69,249,2,127,80,60,159,168,
81,163,64,143,146,157,56,245,188,182,218,33,16,255,243,210,
205,12,19,236,95,151,68,23,196,167,126,61,100,93,25,115,
96,129,79,220,34,42,144,136,70,238,184,20,222,94,11,219,
224,50,58,10,73,6,36,92,194,211,172,98,145,149,228,121,
231,200,55,109,141,213,78,169,108,86,244,234,101,122,174,8,
186,120,37,46,28,166,180,198,232,221,116,31,75,189,139,138,
112,62,181,102,72,3,246,14,97,53,87,185,134,193,29,158,
225,248,152,17,105,217,142,148,155,30,135,233,206,85,40,223,
140,161,137,13,191,230,66,104,65,153,45,15,176,84,187,22
]

RCON = [0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1B,0x36]

def bytes_to_matrix(b):
    return [[b[r + 4*c] for c in range(4)] for r in range(4)]

def matrix_to_bytes(m):
    return bytes([m[r][c] for c in range(4) for r in range(4)])

def xor_words(a, b):
    return [i ^ j for i, j in zip(a, b)]

def gmul(a, b):
    p = 0
    for i in range(8):
        if b & 1:
            p ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= 0x1B
        b >>= 1
    return p

def sub_bytes(s):
    for i in range(4):
        for j in range(4):
            s[i][j] = S_BOX[s[i][j]]

def shift_rows(s):
    s[1] = s[1][1:] + s[1][:1]
    s[2] = s[2][2:] + s[2][:2]
    s[3] = s[3][3:] + s[3][:3]

def mix_columns(s):
    for c in range(4):
        a0 = s[0][c]
        a1 = s[1][c]
        a2 = s[2][c]
        a3 = s[3][c]

        s[0][c] = gmul(a0,2) ^ gmul(a1,3) ^ a2 ^ a3
        s[1][c] = a0 ^ gmul(a1,2) ^ gmul(a2,3) ^ a3
        s[2][c] = a0 ^ a1 ^ gmul(a2,2) ^ gmul(a3,3)
        s[3][c] = gmul(a0,3) ^ a1 ^ a2 ^ gmul(a3,2)

def add_round_key(s, k):
    for i in range(4):
        for j in range(4):
            s[i][j] ^= k[i][j]

def expand_key(master_key):
    key_columns = [list(master_key[i:i+4]) for i in range(0, 16, 4)]
    iteration = 0

    while len(key_columns) < 4 * (Nr + 1):
        word = list(key_columns[-1])

        if len(key_columns) % Nk == 0:
            # Rotate
            word = word[1:] + word[:1]
            # SubBytes
            word = [S_BOX[b] for b in word]
            # RCON
            word[0] ^= RCON[iteration]
            iteration += 1

        word = xor_words(word, key_columns[-Nk])
        key_columns.append(word)

    # Convert words into round key matrices (column-major)
    round_keys = []
    for r in range(Nr + 1):
        round_key = [[0]*4 for _ in range(4)]
        words = key_columns[4*r:4*(r+1)]

        for c in range(4):
            for r_ in range(4):
                round_key[r_][c] = words[c][r_]

        round_keys.append(round_key)

    return round_keys

def encrypt_block(block, round_keys):
    state = bytes_to_matrix(block)
    add_round_key(state, round_keys[0])

    for r in range(1,10):
        sub_bytes(state)
        shift_rows(state)
        mix_columns(state)
        add_round_key(state, round_keys[r])

    sub_bytes(state)
    shift_rows(state)
    add_round_key(state, round_keys[10])

    return matrix_to_bytes(state)

def pad(data):
    pad_len = BLOCK_SIZE - len(data) % BLOCK_SIZE
    return data + bytes([pad_len]*pad_len)

def encrypt(key, plaintext):
    round_keys = expand_key(key)
    plaintext = pad(plaintext)
    ciphertext = b''

    for i in range(0, len(plaintext), BLOCK_SIZE):
        ciphertext += encrypt_block(plaintext[i:i+16], round_keys)

    return ciphertext

if __name__ == "__main__":
    key = bytes.fromhex(sys.argv[1])
    msg = sys.argv[2].encode()
    print(encrypt(key, msg).hex())

# if __name__ == "__main__":

#     # NIST AES-128 test vector
#     key = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
#     plaintext = bytes.fromhex("00112233445566778899aabbccddeeff")

#     round_keys = expand_key(key)
#     ciphertext = encrypt_block(plaintext, round_keys)

#     print("Ciphertext:", ciphertext.hex())
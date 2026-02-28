import sys
from aesencrypt import expand_key, bytes_to_matrix, matrix_to_bytes, add_round_key, gmul, S_BOX

BLOCK_SIZE = 16

INV_S_BOX = [0]*256
for i,v in enumerate(S_BOX):
    INV_S_BOX[v] = i

def inv_sub_bytes(s):
    for i in range(4):
        for j in range(4):
            s[i][j] = INV_S_BOX[s[i][j]]

def inv_shift_rows(s):
    s[1] = s[1][-1:] + s[1][:-1]
    s[2] = s[2][-2:] + s[2][:-2]
    s[3] = s[3][-3:] + s[3][:-3]

def inv_mix_columns(s):
    for c in range(4):
        a0 = s[0][c]
        a1 = s[1][c]
        a2 = s[2][c]
        a3 = s[3][c]

        s[0][c] = gmul(a0,14) ^ gmul(a1,11) ^ gmul(a2,13) ^ gmul(a3,9)
        s[1][c] = gmul(a0,9)  ^ gmul(a1,14) ^ gmul(a2,11) ^ gmul(a3,13)
        s[2][c] = gmul(a0,13) ^ gmul(a1,9)  ^ gmul(a2,14) ^ gmul(a3,11)
        s[3][c] = gmul(a0,11) ^ gmul(a1,13) ^ gmul(a2,9)  ^ gmul(a3,14)

def decrypt_block(block, round_keys):
    state = bytes_to_matrix(block)
    add_round_key(state, round_keys[10])

    for r in range(9,0,-1):
        inv_shift_rows(state)
        inv_sub_bytes(state)
        add_round_key(state, round_keys[r])
        inv_mix_columns(state)

    inv_shift_rows(state)
    inv_sub_bytes(state)
    add_round_key(state, round_keys[0])

    return matrix_to_bytes(state)

def unpad(data):
    return data[:-data[-1]]

def decrypt(key, ciphertext):
    round_keys = expand_key(key)
    plaintext = b''

    for i in range(0, len(ciphertext), BLOCK_SIZE):
        plaintext += decrypt_block(ciphertext[i:i+16], round_keys)

    return unpad(plaintext)

if __name__ == "__main__":
    key = bytes.fromhex(sys.argv[1])
    ciphertext = bytes.fromhex(sys.argv[2])
    print(decrypt(key, ciphertext).decode())
import os
import sys
from aesencrypt import encrypt
from aesdecrypt import decrypt

if __name__ == "__main__":
    if len(sys.argv) > 1:
        message = sys.argv[1].encode()
    else:
        message = input("Enter plaintext: ").encode()

    key = os.urandom(16)

    print("Secret Key:", key.hex())

    ciphertext = encrypt(key, message)
    print("Ciphertext:", ciphertext.hex())

    decrypted = decrypt(key, ciphertext)
    print("Decrypted:", decrypted.decode())
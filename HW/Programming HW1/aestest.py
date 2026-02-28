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

    print("Secret Key:", " ".join(f"{b:02X}" for b in key))

    ciphertext = encrypt(key, message)
    print("Ciphertext:", " ".join(f"{b:02X}" for b in ciphertext))

    decrypted = decrypt(key, ciphertext)
    print("Decrypted:", decrypted.decode())
"""Why encrypted values cannot be stored back into a normal image. Usage: python exp.py

A normal image holds 0 to 255 per colour. Ciphertexts here go up to 104,328.
"""
import numpy as np


def main():
    ciphertexts = np.array([255, 256, 104328], dtype=np.uint32)
    as_pixels = ciphertexts.astype(np.uint8)
    print("ciphertexts:         ", ciphertexts)
    print("stored as 8-bit:     ", as_pixels, "<- the values are lost")
    print("stored as 32-bit:    ", ciphertexts.astype(np.uint32))


if __name__ == "__main__":
    main()

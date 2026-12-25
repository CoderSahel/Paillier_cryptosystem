"""Encrypt every pixel of an image with Paillier, then decrypt it again.

Usage: python image_encry.py [picture]     (no picture: uses a small generated one)

The key is tiny (n = 17 * 19 = 323) so that it runs quickly. It hides nothing.
Ciphertexts go up to n*n - 1 = 104,328, which does not fit in an 8-bit pixel, so they
are saved as whole numbers in encrypted.npy. encrypted_preview.png is only for looking at.
"""
import argparse
from math import gcd
from pathlib import Path

import numpy as np
from PIL import Image

from new import decrypt, make_key

PUBLIC, PRIVATE = make_key(17, 19, g=112)
N, G = PUBLIC
NSQ = N * N


def encrypt_pixels(pixels):
    g_powers = np.array([pow(G, m, NSQ) for m in range(256)], dtype=np.int64)
    r_powers = np.array([pow(r, N, NSQ) for r in range(1, N) if gcd(r, N) == 1], dtype=np.int64)
    # default_rng is fine for a lesson; real encryption needs a secure random source
    picks = np.random.default_rng().integers(0, len(r_powers), size=pixels.shape)
    return (g_powers[pixels] * r_powers[picks] % NSQ).astype(np.uint32)


def decrypt_pixels(cipher):
    values, where = np.unique(cipher, return_inverse=True)
    plain = np.array([decrypt(PUBLIC, PRIVATE, int(c)) for c in values], dtype=np.uint8)
    return plain[where].reshape(cipher.shape)


def sample_image():
    x, y = np.meshgrid(np.arange(160), np.arange(120))
    return Image.fromarray(np.stack([x, y * 2, 255 - x], axis=-1).astype(np.uint8))


def main():
    parser = argparse.ArgumentParser(description="Encrypt and decrypt the pixels of an image.")
    parser.add_argument("image", nargs="?", help="picture to encrypt")
    parser.add_argument("--out", default="output", help="folder for the results")
    args = parser.parse_args()

    img = Image.open(args.image).convert("RGB") if args.image else sample_image()
    pixels = np.asarray(img)
    cipher = encrypt_pixels(pixels)
    plain = decrypt_pixels(cipher)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / "encrypted.npy", cipher)
    Image.fromarray((cipher * 255.0 / (NSQ - 1)).astype(np.uint8)).save(out / "encrypted_preview.png")
    Image.fromarray(plain).save(out / "deciphered.png")
    print(f"Saved to {out}/. Decrypted image matches the original: {np.array_equal(pixels, plain)}")


if __name__ == "__main__":
    main()

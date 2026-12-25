"""Paillier in Python: encrypt two numbers, then add and subtract them while encrypted.

Usage: python new.py [a] [b] [prime_bits]
Learning only. Based on https://asecuritysite.com/encryption/homdiff
"""
import argparse
import secrets
from math import gcd, lcm

from Crypto.Util.number import getPrime


def make_key(p, q, g=None):
    """Return (public, private) as ((n, g), (lambda, mu)) for two different primes."""
    n = p * q
    if p == q or gcd(n, (p - 1) * (q - 1)) != 1:
        raise ValueError("p and q do not work together")
    lam = lcm(p - 1, q - 1)
    while True:
        candidate = g if g is not None else 2 + secrets.randbelow(n * n - 2)
        if gcd(candidate, n) == 1:
            l = (pow(candidate, lam, n * n) - 1) // n
            if gcd(l, n) == 1:
                return (n, candidate), (lam, pow(l, -1, n))
        if g is not None:
            raise ValueError("g does not work with this n")


def genparams(primebits=1024):
    while True:
        p, q = getPrime(primebits), getPrime(primebits)
        if p != q and gcd(p * q, (p - 1) * (q - 1)) == 1:
            return make_key(p, q)


def random_unit(n):
    while True:
        r = secrets.randbelow(n)
        if r and gcd(r, n) == 1:
            return r


def encrypt(public, m):
    n, g = public
    if not 0 <= m < n:
        raise ValueError("message must be between 0 and n - 1")
    # r is new every time, so equal messages give different ciphertexts
    return pow(g, m, n * n) * pow(random_unit(n), n, n * n) % (n * n)


def decrypt(public, private, cipher):
    n, _ = public
    lam, mu = private
    return (pow(cipher, lam, n * n) - 1) // n * mu % n


def add(public, c1, c2):
    n, _ = public
    return c1 * c2 % (n * n)


def sub(public, c1, c2):
    n, _ = public
    return c1 * pow(c2, -1, n * n) % (n * n)


def signed(public, m):
    """Values above n/2 stand for negative numbers."""
    n, _ = public
    return m - n if m > n // 2 else m


def main():
    parser = argparse.ArgumentParser(description="Add and subtract two encrypted numbers.")
    parser.add_argument("a", type=int, nargs="?", default=9)
    parser.add_argument("b", type=int, nargs="?", default=3)
    parser.add_argument("prime_bits", type=int, nargs="?", default=1024,
                        help="size of each prime, at least 16 (default 1024)")
    args = parser.parse_args()
    if args.prime_bits < 16:
        parser.error("prime_bits must be at least 16")

    public, private = genparams(args.prime_bits)
    if not (0 <= args.a < public[0] // 4 and 0 <= args.b < public[0] // 4):
        parser.error("a and b must be 0 or more, and small compared with the key")
    enc_a, enc_b = encrypt(public, args.a), encrypt(public, args.b)
    print(f"Public key: g={public[1]}, n={public[0]}\n")
    print(f"Private key (shown for learning): lambda={private[0]}\nMu={private[1]}\n")
    print(f"Encrypted a={enc_a}\nEncrypted b={enc_b}\n")
    total = decrypt(public, private, add(public, enc_a, enc_b))
    diff = signed(public, decrypt(public, private, sub(public, enc_a, enc_b)))
    print(f"Val1={args.a}, Val2={args.b}. Sum: {total}. Diff: {diff}")


if __name__ == "__main__":
    main()

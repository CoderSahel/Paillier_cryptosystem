// Paillier with BigInt. For learning only: small keys and no protection against timing attacks.
(function (root) {
  'use strict';

  function gcd(a, b) {
    while (b) [a, b] = [b, a % b];
    return a;
  }

  function modPow(base, exp, mod) {
    let result = 1n;
    base %= mod;
    while (exp > 0n) {
      if (exp & 1n) result = (result * base) % mod;
      base = (base * base) % mod;
      exp >>= 1n;
    }
    return result;
  }

  function modInverse(a, m) {
    let [r0, r1, t0, t1] = [m, a % m, 0n, 1n];
    while (r1) {
      const q = r0 / r1;
      [r0, r1] = [r1, r0 - q * r1];
      [t0, t1] = [t1, t0 - q * t1];
    }
    if (r0 !== 1n) throw new Error('No inverse');
    return t0 < 0n ? t0 + m : t0;
  }

  function randomBits(bits) {
    const bytes = crypto.getRandomValues(new Uint8Array(Math.ceil(bits / 8)));
    let value = 0n;
    for (const b of bytes) value = (value << 8n) | BigInt(b);
    return value & ((1n << BigInt(bits)) - 1n);
  }

  function randomBelow(limit) {
    const bits = limit.toString(2).length;
    let value;
    do value = randomBits(bits); while (value >= limit);
    return value;
  }

  function randomUnit(n) {
    let r;
    do r = randomBelow(n); while (r === 0n || gcd(r, n) !== 1n);
    return r;
  }

  // Miller-Rabin
  function isProbablePrime(n, rounds = 24) {
    if (n < 2n) return false;
    for (const p of [2n, 3n, 5n, 7n, 11n, 13n, 17n, 19n, 23n, 29n, 31n, 37n]) {
      if (n === p) return true;
      if (n % p === 0n) return false;
    }
    let d = n - 1n;
    let s = 0;
    while (!(d & 1n)) { d >>= 1n; s++; }
    next: for (let i = 0; i < rounds; i++) {
      let x = modPow(2n + randomBelow(n - 3n), d, n);
      if (x === 1n || x === n - 1n) continue;
      for (let j = 1; j < s; j++) {
        x = (x * x) % n;
        if (x === n - 1n) continue next;
      }
      return false;
    }
    return true;
  }

  function randomPrime(bits) {
    const top = 3n << BigInt(bits - 2); // top two bits set, so p * q has the full length
    let candidate;
    do candidate = randomBits(bits) | top | 1n; while (!isProbablePrime(candidate));
    return candidate;
  }

  function generateKeys(bits) {
    let p, q, n, phi;
    do {
      p = randomPrime(bits / 2);
      q = randomPrime(bits / 2);
      n = p * q;
      phi = (p - 1n) * (q - 1n);
    } while (p === q || gcd(n, phi) !== 1n);
    const nsq = n * n;
    const lambda = phi / gcd(p - 1n, q - 1n);
    const g = n + 1n; // a standard choice of g that always works
    const mu = modInverse((modPow(g, lambda, nsq) - 1n) / n, n);
    return { p, q, n, nsq, g, lambda, mu };
  }

  function encrypt(key, m) {
    if (m < 0n || m >= key.n) throw new RangeError('Message must be between 0 and n - 1');
    const r = randomUnit(key.n);
    return (modPow(key.g, m, key.nsq) * modPow(r, key.n, key.nsq)) % key.nsq;
  }

  function decrypt(key, c) {
    return (((modPow(c, key.lambda, key.nsq) - 1n) / key.n) * key.mu) % key.n;
  }

  function add(key, c1, c2) {
    return (c1 * c2) % key.nsq;
  }

  const api = { generateKeys, encrypt, decrypt, add, isProbablePrime, modInverse, modPow };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Paillier = api;
})(globalThis);

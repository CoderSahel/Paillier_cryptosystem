// Run: node --test tests/site.test.js
const test = require('node:test');
const assert = require('node:assert/strict');
const P = require('../docs/paillier.js');

test('small keys encrypt, add and decrypt', () => {
  for (const bits of [64, 128, 256]) {
    for (let i = 0; i < 10; i++) {
      const key = P.generateKeys(bits);
      assert.equal(key.n.toString(2).length, bits);
      const c1 = P.encrypt(key, 999999999999n), c2 = P.encrypt(key, 345n);
      assert.equal(P.decrypt(key, c1), 999999999999n);
      assert.equal(P.decrypt(key, P.add(key, c1, c2)), 1000000000344n);
      assert.notEqual(c2, P.encrypt(key, 345n));
      assert.equal(P.decrypt(key, P.encrypt(key, 0n)), 0n);
    }
  }
});

test('messages outside the range are rejected', () => {
  const key = P.generateKeys(64);
  assert.throws(() => P.encrypt(key, key.n), RangeError);
  assert.throws(() => P.encrypt(key, -1n), RangeError);
});

test('prime check tells primes from composites', () => {
  for (const p of [2n, 41n, 65537n, 4294967291n]) assert.ok(P.isProbablePrime(p));
  for (const c of [0n, 1n, 561n, 1681n, 4294967297n]) assert.ok(!P.isProbablePrime(c));
});

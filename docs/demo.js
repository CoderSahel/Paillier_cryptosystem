(function () {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const P = window.Paillier;
  let key = null, c1 = null, c2 = null, sum = null;

  function show(id, value) {
    $(id).textContent = value === null ? '—' : String(value);
  }

  function say(text, isError) {
    $('message').textContent = text;
    $('message').classList.toggle('error', Boolean(isError));
  }

  function refresh() {
    show('c1', c1); show('c2', c2); show('csum', sum);
    $('encrypt').disabled = !key;
    $('add').disabled = c1 === null;
    $('decrypt').disabled = sum === null;
  }

  function clearFrom(step) {
    if (step <= 2) c1 = c2 = null;
    if (step <= 3) sum = null;
    show('result', null);
    $('check').textContent = '';
    refresh();
  }

  function newKeys() {
    key = P.generateKeys(Number($('bits').value));
    show('n', key.n); show('g', key.g); show('lambda', key.lambda); show('mu', key.mu);
    clearFrom(2);
  }

  function readNumber(id, name) {
    const text = $(id).value.trim();
    if (!/^\d{1,12}$/.test(text)) throw new Error(`${name} must be a whole number from 0 to 999999999999.`);
    return BigInt(text);
  }

  $('keys').addEventListener('click', () => {
    newKeys();
    say('New keys made. Anything encrypted with the old keys was cleared.');
  });
  $('bits').addEventListener('change', () => {
    newKeys();
    say('New keys made at the size you picked.');
  });
  for (const id of ['a', 'b']) {
    $(id).addEventListener('input', () => {
      clearFrom(2);
      say('Number changed. Press Encrypt.');
    });
  }

  $('numbers').addEventListener('submit', (event) => {
    event.preventDefault();
    if (!key) return;
    clearFrom(2);
    try {
      const a = readNumber('a', 'The first number');
      const b = readNumber('b', 'The second number');
      c1 = P.encrypt(key, a);
      c2 = P.encrypt(key, b);
      say('Encrypted. Press Encrypt again: the same numbers give different ciphertexts.');
    } catch (error) {
      say(error.message, true);
    }
    refresh();
  });

  $('add').addEventListener('click', () => {
    sum = P.add(key, c1, c2);
    show('result', null);
    $('check').textContent = '';
    refresh();
    say('Added without decrypting. Only the public key was used.');
  });

  $('decrypt').addEventListener('click', () => {
    const result = P.decrypt(key, sum);
    show('result', result);
    const a = BigInt($('a').value.trim()), b = BigInt($('b').value.trim());
    $('check').textContent = `${a} + ${b} = ${a + b}. ${result === a + b ? 'It matches.' : 'It does not match.'}`;
    say('Decrypted with the private key.');
  });

  try {
    newKeys();
    say('Keys are ready. Choose two numbers and press Encrypt.');
  } catch (error) {
    say('This demo needs a newer browser with BigInt support.', true);
  }
})();

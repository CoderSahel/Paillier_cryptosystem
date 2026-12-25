# Paillier cryptosystem

Paillier is a kind of encryption that lets you add numbers while they stay encrypted. This project shows how it works in Java, Python and C.

**For learning only.** Do not use it to protect real data.

- **Project website, with a demo you can try:** https://codersahel.github.io/Paillier_cryptosystem/

## What is here

| File | What it does |
|---|---|
| `Paillier.java` | Makes keys, encrypts, decrypts, adds two encrypted numbers, and multiplies one by a known number |
| `PaillierBasic.java` | Encrypts and decrypts one number you type in (it was called `paillier.java`) |
| `new.py` | Adds and subtracts two encrypted numbers |
| `image_encry.py` | Encrypts every pixel of a picture, then decrypts it |
| `image.py`, `exp.py` | Small NumPy experiments: images as arrays, and why encrypted values do not fit in 8-bit pixels |
| `crypto.c` | The same maths with a tiny key |
| `docs/` | The project website |

## Run it

**Java** (11 or newer):

```bash
javac -d build *.java
java -cp build Paillier          # 2048-bit key
java -cp build Paillier 64       # small key, easier to read
java -cp build PaillierBasic
```

**Python** (3.9 or newer):

```bash
pip install -r requirements.txt
python new.py 9 3
python image_encry.py my-picture.png   # leave out the picture to use a generated one
```

Results of `image_encry.py` go in `output/`.

**C:**

```bash
cc crypto.c -o crypto
./crypto 22
```

## Tests

```bash
javac -d build *.java tests/PaillierTest.java && java -cp build PaillierTest
python -m unittest discover tests
node --test tests/site.test.js
```

## Limits

- No expert has reviewed this code.
- The programs print the private key so you can follow the steps. Real software must never do that.
- `image_encry.py`, `crypto.c` and the website use very small keys that are easy to break.
- Totals wrap around when they reach `n`. Two encrypted numbers cannot be multiplied together.

## References

- `new.py` is based on https://asecuritysite.com/encryption/homdiff
- [Paillier's original paper](https://www.cs.tau.ac.il/~fiat/crypt07/papers/Pai99pai.pdf)
- [Homomorphic encryption basics](https://www.cae.tntech.edu/~mmahmoud/teaching_files/grad/ECE7970/S16/slides/Homomorphic_basics.pdf)
- [ScienceDirect topic page](https://www.sciencedirect.com/topics/computer-science/paillier-cryptosystem)
- https://eprint.iacr.org/2015/864.pdf
- https://ntnuopen.ntnu.no/ntnu-xmlui/bitstream/handle/11250/2410268/15986_FULLTEXT.pdf
- [Intel's Paillier library](https://www.intel.com/content/www/us/en/developer/articles/technical/homomorphic-encryption/iso-compliant-paillier-cryptosystem-library.html)
- https://dl.acm.org/doi/fullHtml/10.1145/3485832.3485842

The PDFs in this folder are the notes and papers used while learning. The papers belong to their authors and publishers.

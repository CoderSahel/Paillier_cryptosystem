/* Paillier with a tiny key (p = 17, q = 19), for learning only.
 *
 * The first version used pow(), which returns a double and loses digits, so its
 * decryption never worked. This one takes the remainder after every step, so no
 * number gets larger than n^4 and everything fits in 64 bits.
 *
 * Build: cc -Wall -Wextra crypto.c -o crypto     Run: ./crypto [message 0-322]
 */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

typedef unsigned long long u64;

static const u64 p = 17, q = 19;

static u64 gcd(u64 a, u64 b)
{
    while (b) {
        u64 t = a % b;
        a = b;
        b = t;
    }
    return a;
}

static u64 lcm(u64 a, u64 b)
{
    return a / gcd(a, b) * b;
}

/* base^exp mod m, by repeated squaring */
static u64 powmod(u64 base, u64 exp, u64 m)
{
    u64 result = 1;
    base %= m;
    while (exp) {
        if (exp & 1)
            result = result * base % m;
        base = base * base % m;
        exp >>= 1;
    }
    return result;
}

/* Returns 0 if there is no inverse. */
static u64 invmod(u64 a, u64 m)
{
    for (u64 x = 1; x < m; x++)
        if (a % m * x % m == 1)
            return x;
    return 0;
}

static u64 encrypt(u64 n, u64 g, u64 m)
{
    u64 r, nsq = n * n;
    do
        r = (u64)rand() % n; /* rand() is not secure: real code needs a secure source */
    while (r == 0 || gcd(r, n) != 1);
    printf("r=%llu\n", r);
    return powmod(g, m, nsq) * powmod(r, n, nsq) % nsq;
}

static u64 decrypt(u64 n, u64 lambda, u64 mu, u64 cipher)
{
    u64 l = (powmod(cipher, lambda, n * n) - 1) / n;
    return l * mu % n;
}

int main(int argc, char **argv)
{
    u64 n = p * q, g = 112, m = 22;

    if (argc > 1) {
        char *end;
        long long value = strtoll(argv[1], &end, 10);
        if (end == argv[1] || *end || value < 0 || (u64)value >= n) {
            fprintf(stderr, "The message must be a whole number from 0 to %llu\n", n - 1);
            return 1;
        }
        m = (u64)value;
    }

    srand((unsigned)time(NULL));
    u64 lambda = lcm(p - 1, q - 1);
    u64 mu = invmod((powmod(g, lambda, n * n) - 1) / n, n);
    if (gcd(g, n) != 1 || mu == 0) {
        fprintf(stderr, "g does not work with this n\n");
        return 1;
    }

    printf("n=%llu g=%llu lambda=%llu mu=%llu\n", n, g, lambda, mu);
    u64 cipher = encrypt(n, g, m);
    u64 decipher = decrypt(n, lambda, mu, cipher);
    printf("message=%llu\ncipher=%llu\ndecipher=%llu\n", m, cipher, decipher);
    return decipher == m ? 0 : 1;
}

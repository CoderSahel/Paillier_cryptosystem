import java.math.BigInteger;
import java.security.SecureRandom;

/**
 * Paillier cryptosystem, for learning only.
 *
 * Adding under encryption:      D(E(m1) * E(m2) mod n^2) = (m1 + m2) mod n
 * Multiplying by a known value: D(E(m1) ^ m2 mod n^2)    = (m1 * m2) mod n
 */
public class Paillier
{
    public static final int DEFAULT_KEY_BITS = 2048;
    private static final int MIN_KEY_BITS = 16;

    private final SecureRandom random = new SecureRandom();
    private BigInteger p, q, n, nsq, lambda, g, mu;

    public Paillier()
    {
        this(DEFAULT_KEY_BITS);
    }

    public Paillier(int keyBits)
    {
        keygeneration(keyBits);
    }

    /** L(x) = (x - 1) / n */
    private BigInteger l(BigInteger x)
    {
        return x.subtract(BigInteger.ONE).divide(n);
    }

    private void keygeneration(int keyBits)
    {
        if (keyBits < MIN_KEY_BITS || keyBits % 2 != 0)
            throw new IllegalArgumentException("Key size must be an even number of bits, at least " + MIN_KEY_BITS);

        BigInteger p1, q1;
        do
        {
            p = BigInteger.probablePrime(keyBits / 2, random);
            q = BigInteger.probablePrime(keyBits / 2, random);
            n = p.multiply(q);
            p1 = p.subtract(BigInteger.ONE);
            q1 = q.subtract(BigInteger.ONE);
        }
        while (p.equals(q) || n.bitLength() != keyBits || !n.gcd(p1.multiply(q1)).equals(BigInteger.ONE));

        nsq = n.multiply(n);
        lambda = p1.multiply(q1).divide(p1.gcd(q1)); // lcm(p-1, q-1)

        // g is good when it is invertible mod n^2 and L(g^lambda mod n^2) is invertible mod n
        while (true)
        {
            g = randomUnit(nsq);
            BigInteger lg = l(g.modPow(lambda, nsq));
            if (lg.gcd(n).equals(BigInteger.ONE))
            {
                mu = lg.modInverse(n);
                return;
            }
        }
    }

    /** Random value in [1, limit) that shares no factor with n. */
    private BigInteger randomUnit(BigInteger limit)
    {
        BigInteger r;
        do
        {
            r = new BigInteger(limit.bitLength(), random);
        }
        while (r.signum() == 0 || r.compareTo(limit) >= 0 || !r.gcd(n).equals(BigInteger.ONE));
        return r;
    }

    public BigInteger encryption(BigInteger m)
    {
        if (m.signum() < 0 || m.compareTo(n) >= 0)
            throw new IllegalArgumentException("Message must be between 0 and n - 1");
        BigInteger r = randomUnit(n); // new for every message, so equal messages look different
        return g.modPow(m, nsq).multiply(r.modPow(n, nsq)).mod(nsq);
    }

    public BigInteger decryption(BigInteger c)
    {
        if (c.signum() <= 0 || c.compareTo(nsq) >= 0 || !c.gcd(n).equals(BigInteger.ONE))
            throw new IllegalArgumentException("Not a valid cipher text for this key");
        return l(c.modPow(lambda, nsq)).multiply(mu).mod(n);
    }

    /** Cipher text of m1 + m2, made without decrypting. */
    public BigInteger add(BigInteger c1, BigInteger c2)
    {
        return c1.multiply(c2).mod(nsq);
    }

    /** Cipher text of m * k, made without decrypting. */
    public BigInteger multiply(BigInteger c, BigInteger k)
    {
        return c.modPow(k, nsq);
    }

    public BigInteger getN()
    {
        return n;
    }

    /** Prints the private values too. Never do that outside a lesson. */
    public void printKeys()
    {
        System.out.println("Public key:  n=" + n + "\n             g=" + g);
        System.out.println("Private key: p=" + p + "\n             q=" + q);
        System.out.println("             lambda=" + lambda + "\n             mu=" + mu);
    }

    public static void main(String[] args)
    {
        Paillier en = new Paillier(args.length > 0 ? Integer.parseInt(args[0]) : DEFAULT_KEY_BITS);
        en.printKeys();

        BigInteger m1 = new BigInteger("76576");
        BigInteger m2 = new BigInteger("64656");
        BigInteger cipher1 = en.encryption(m1);
        BigInteger cipher2 = en.encryption(m2);

        System.out.println("\ncipher text for message 1: " + cipher1);
        System.out.println("\ncipher text for message 2: " + cipher2);
        System.out.println("\ndecrypted message 1: " + en.decryption(cipher1));
        System.out.println("decrypted message 2: " + en.decryption(cipher2));

        System.out.println("\noriginal sum:      " + m1.add(m2).mod(en.n));
        System.out.println("decrypted sum:     " + en.decryption(en.add(cipher1, cipher2)));
        System.out.println("original product:  " + m1.multiply(m2).mod(en.n));
        System.out.println("decrypted product: " + en.decryption(en.multiply(cipher1, m2)));
    }
}

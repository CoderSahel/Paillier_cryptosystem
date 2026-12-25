import java.math.BigInteger;

/** Run: javac -d build *.java tests/PaillierTest.java && java -cp build PaillierTest */
public class PaillierTest
{
    private static void check(boolean ok, String what)
    {
        if (!ok) throw new AssertionError(what);
        System.out.println("ok - " + what);
    }

    private static boolean rejects(Runnable r)
    {
        try { r.run(); return false; }
        catch (IllegalArgumentException e) { return true; }
    }

    public static void main(String[] args)
    {
        BigInteger a = BigInteger.valueOf(76576), b = BigInteger.valueOf(64656);
        for (int bits : new int[] {64, 512, 2048})
        {
            Paillier k = new Paillier(bits);
            BigInteger ca = k.encryption(a), cb = k.encryption(b);
            check(k.getN().bitLength() == bits, bits + "-bit key has the requested size");
            check(k.decryption(ca).equals(a), bits + "-bit round trip");
            check(k.decryption(k.add(ca, cb)).equals(a.add(b)), bits + "-bit encrypted addition");
            check(k.decryption(k.multiply(ca, b)).equals(a.multiply(b)), bits + "-bit multiplication by a known value");
            check(!ca.equals(k.encryption(a)), bits + "-bit equal messages give different cipher texts");
        }
        Paillier k = new Paillier(64);
        BigInteger max = k.getN().subtract(BigInteger.ONE);
        check(k.decryption(k.encryption(BigInteger.ZERO)).signum() == 0, "zero works");
        check(k.decryption(k.encryption(max)).equals(max), "largest message works");
        check(rejects(() -> k.encryption(k.getN())), "message of n is rejected");
        check(rejects(() -> k.encryption(BigInteger.ONE.negate())), "negative message is rejected");
        check(rejects(() -> k.decryption(BigInteger.ZERO)), "bad cipher text is rejected");
        // Small keys hit unlucky primes and generators most often.
        for (int i = 0; i < 300; i++)
        {
            Paillier s = new Paillier(16);
            BigInteger m = BigInteger.valueOf(i);
            if (!s.decryption(s.encryption(m)).equals(m)) throw new AssertionError("tiny key failed");
        }
        check(true, "300 tiny keys work");
    }
}

import java.math.BigInteger;
import java.util.Scanner;

/** Basic encryption and decryption of one number that you type in. Uses Paillier.java. */
public class PaillierBasic
{
    public static void main(String[] args)
    {
        Paillier en = new Paillier();
        en.printKeys();

        try (Scanner in = new Scanner(System.in))
        {
            System.out.println("\nEnter a whole number to encrypt:");
            BigInteger m = new BigInteger(in.nextLine().trim());
            BigInteger cipher = en.encryption(m);
            System.out.println("\ncipher=" + cipher);
            System.out.println("\ndecipher=" + en.decryption(cipher));
        }
        catch (NumberFormatException e)
        {
            System.err.println("That is not a whole number.");
            System.exit(1);
        }
        catch (IllegalArgumentException e)
        {
            System.err.println(e.getMessage());
            System.exit(1);
        }
    }
}

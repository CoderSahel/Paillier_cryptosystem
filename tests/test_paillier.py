"""Run from the project folder: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import image_encry  # noqa: E402
import new  # noqa: E402


class Numbers(unittest.TestCase):
    def setUp(self):
        self.public, self.private = new.genparams(64)

    def dec(self, c):
        return new.decrypt(self.public, self.private, c)

    def test_round_trip(self):
        for m in (0, 1, 76576, self.public[0] - 1):
            self.assertEqual(self.dec(new.encrypt(self.public, m)), m)

    def test_add_and_subtract(self):
        a, b = new.encrypt(self.public, 3), new.encrypt(self.public, 9)
        self.assertEqual(self.dec(new.add(self.public, a, b)), 12)
        self.assertEqual(new.signed(self.public, self.dec(new.sub(self.public, a, b))), -6)

    def test_equal_messages_look_different(self):
        self.assertNotEqual(new.encrypt(self.public, 5), new.encrypt(self.public, 5))

    def test_out_of_range(self):
        for m in (-1, self.public[0]):
            with self.assertRaises(ValueError):
                new.encrypt(self.public, m)


class Images(unittest.TestCase):
    def test_every_pixel_value_survives(self):
        pixels = np.arange(256 * 3, dtype=np.uint16).reshape(16, 16, 3).astype(np.uint8)
        cipher = image_encry.encrypt_pixels(pixels)
        self.assertGreater(cipher.max(), 255)
        self.assertTrue(np.array_equal(image_encry.decrypt_pixels(cipher), pixels))


if __name__ == "__main__":
    unittest.main()

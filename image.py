"""Turn an image into a NumPy array and back. Usage: python image.py picture.png"""
import sys

import numpy as np
from PIL import Image


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python image.py picture.png")
    numpydata = np.asarray(Image.open(sys.argv[1]))
    print(numpydata)
    print(type(numpydata), numpydata.shape, numpydata.dtype)

    pil_image = Image.fromarray(numpydata)
    print(pil_image.mode, pil_image.size)
    pil_image.save("new.png")
    print("Saved new.png")


if __name__ == "__main__":
    main()

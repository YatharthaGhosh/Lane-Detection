"""Detect lanes in a single image.

Usage:
    python Lanes_Image.py                   # runs on test_image.jpg
    python Lanes_Image.py road.jpg          # runs on your own image
    python Lanes_Image.py road.jpg out.jpg  # also saves the result

Press any key to close the window.
"""
import sys
from pathlib import Path

import cv2

from lane_detection import LaneTracker

HERE = Path(__file__).resolve().parent


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "test_image.jpg"
    image = cv2.imread(str(source))
    if image is None:
        sys.exit(f"Could not read image: {source}")

    result, lanes_drawn = LaneTracker().process(image)
    print(f"Lanes drawn: {lanes_drawn}")

    if len(sys.argv) > 2:
        cv2.imwrite(sys.argv[2], result)
        print(f"Saved: {sys.argv[2]}")

    cv2.imshow("Lane Detection Result", result)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()

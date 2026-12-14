"""Detect lanes in a video and show them live with an FPS counter.

Usage:
    python Lanes_Video.py                 # runs on test2.mp4
    python Lanes_Video.py my_drive.mp4    # runs on your own video
    python Lanes_Video.py --benchmark     # no window, prints speed and coverage

Press q to quit the window.
"""
import sys
import time
from pathlib import Path

import cv2

from lane_detection import LaneTracker

HERE = Path(__file__).resolve().parent


def main():
    args = [a for a in sys.argv[1:] if a != "--benchmark"]
    benchmark = "--benchmark" in sys.argv
    video = Path(args[0]) if args else HERE / "test2.mp4"

    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        sys.exit(f"Could not open video: {video}")

    tracker = LaneTracker()
    frames = both_lanes = 0
    start = time.perf_counter()
    fps = 0.0

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        t0 = time.perf_counter()
        result, lanes_drawn = tracker.process(frame)
        frames += 1
        both_lanes += lanes_drawn == 2
        # Smoothed processing speed (excludes video decoding and display).
        fps = 0.9 * fps + 0.1 / max(time.perf_counter() - t0, 1e-6)

        if benchmark:
            continue
        cv2.putText(result, f"{fps:.0f} FPS", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        cv2.imshow("Lane Detection - Video", result)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

    elapsed = time.perf_counter() - start
    if frames:
        print(f"{frames} frames in {elapsed:.1f} s "
              f"({frames / elapsed:.0f} FPS end to end); "
              f"both lanes drawn on {100 * both_lanes / frames:.1f}% of frames")


if __name__ == "__main__":
    main()

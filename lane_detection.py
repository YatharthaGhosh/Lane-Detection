"""Lane detection pipeline shared by the image and video scripts.

Classical computer vision, no neural network:
grayscale -> Gaussian blur -> Canny edges -> region-of-interest mask
-> probabilistic Hough transform -> per-side slope/intercept averaging.
"""
import cv2
import numpy as np

# Segments flatter than this are road markings, shadows or the car bonnet,
# not lane lines, and a near-zero slope would blow up the extrapolation.
MIN_ABS_SLOPE = 0.5


def canny(image):
    """Edge map of a BGR image (OpenCV loads images as BGR)."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    return cv2.Canny(blur, 50, 150)


def region_of_interest(edges):
    """Keep only the triangle of road in front of the car."""
    height = edges.shape[0]
    polygon = np.array([[(200, height), (1100, height), (550, 250)]])
    mask = np.zeros_like(edges)
    cv2.fillPoly(mask, polygon, 255)
    return cv2.bitwise_and(edges, mask)


def detect_segments(edges):
    """Hough line segments as an (N, 4) array of x1, y1, x2, y2.

    OpenCV 4 returns shape (N, 1, 4) and OpenCV 5 returns (N, 4);
    reshaping makes both work.
    """
    lines = cv2.HoughLinesP(edges, 2, np.pi / 180, 100, np.array([]),
                            minLineLength=40, maxLineGap=5)
    if lines is None:
        return np.empty((0, 4), dtype=int)
    return lines.reshape(-1, 4)


def make_points(image, fit):
    """Turn a (slope, intercept) fit into a line from the bottom of the
    image up to 3/5 of its height."""
    slope, intercept = fit
    y1 = image.shape[0]
    y2 = int(y1 * 3 / 5)
    x1 = int((y1 - intercept) / slope)
    x2 = int((y2 - intercept) / slope)
    return [x1, y1, x2, y2]


def average_lanes(segments):
    """Average fit (slope, intercept) for the left and right lane.

    Returns (left_fit, right_fit); a side is None when no segment was found.
    In image coordinates y grows downwards, so the left lane has a
    negative slope and the right lane a positive one.
    """
    left, right = [], []
    for x1, y1, x2, y2 in segments:
        if x1 == x2:
            continue  # vertical: slope undefined
        slope, intercept = np.polyfit((x1, x2), (y1, y2), 1)
        if abs(slope) < MIN_ABS_SLOPE:
            continue
        (left if slope < 0 else right).append((slope, intercept))
    left_fit = np.average(left, axis=0) if left else None
    right_fit = np.average(right, axis=0) if right else None
    return left_fit, right_fit


def draw_lanes(image, lanes):
    """Blend lane lines (blue, 10 px) onto the image."""
    line_image = np.zeros_like(image)
    for x1, y1, x2, y2 in lanes:
        cv2.line(line_image, (x1, y1), (x2, y2), (255, 0, 0), 10)
    return cv2.addWeighted(image, 0.8, line_image, 1, 1)


class LaneTracker:
    """Detects lanes frame by frame, reusing the last good fit for a side
    that is missing in the current frame, so dashed lanes don't flicker."""

    def __init__(self):
        self.left_fit = None
        self.right_fit = None

    def process(self, frame):
        """Return (annotated frame, number of lanes drawn)."""
        segments = detect_segments(region_of_interest(canny(frame)))
        left_fit, right_fit = average_lanes(segments)
        if left_fit is not None:
            self.left_fit = left_fit
        if right_fit is not None:
            self.right_fit = right_fit
        lanes = [make_points(frame, fit)
                 for fit in (self.left_fit, self.right_fit) if fit is not None]
        return draw_lanes(frame, lanes), len(lanes)

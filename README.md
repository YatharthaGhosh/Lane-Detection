# Lane Detection for Road Videos

Detects the left and right lane lines in road images and dashcam video using classical computer vision (OpenCV), with no neural network.

<p align="center">
  <img src="example_output.jpg" alt="Detected lane lines drawn in blue on a road video frame" width="640">
</p>

## Results

On the included 1280×720 test video (1,295 frames):

| Metric | Value |
|---|---|
| Frames where both lanes are detected fresh | 86.1% (1,115 / 1,295) |
| Frames with both lanes drawn (missing side carried over from the last frame) | 100% |
| Longest stretch without a fresh detection on both sides | 23 frames (0.46 s) |
| Processing speed, decode included | ~72–76 FPS on a laptop CPU (above the video's 50 FPS, so it runs in real time) |

Reproduce with `python Lanes_Video.py --benchmark`.

## How it works

1. **Grayscale + Gaussian blur:** remove colour and smooth out noise so edges are cleaner.
2. **Canny edge detection:** find sharp brightness changes, such as paint against asphalt.
3. **Region of interest:** mask everything except a triangle covering the road ahead.
4. **Probabilistic Hough transform** (`cv2.HoughLinesP`): turn edge pixels into straight line segments.
5. **Split and average:** in image coordinates, left-lane segments slope negative and right-lane segments slope positive. Near-horizontal segments (|slope| < 0.5) are dropped as noise. Each side is averaged into one slope/intercept fit.
6. **Extrapolate and draw:** extend each fit from the bottom of the frame to 3/5 of its height and blend it onto the frame.
7. **Tracking (video):** if a side isn't found in a frame (gaps in dashed lanes), the last good fit is reused, so lanes don't flicker.

## Run it

```bash
git clone https://github.com/YatharthaGhosh/Lane-Detection.git
cd Lane-Detection
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python Lanes_Video.py              # test2.mp4, live window with FPS counter (press q to quit)
python Lanes_Video.py my_drive.mp4 # your own video
python Lanes_Video.py --benchmark  # no window; prints speed and detection coverage

python Lanes_Image.py                      # test_image.jpg
python Lanes_Image.py road.jpg result.jpg  # your own image, saving the result
```

Works with OpenCV 4 and OpenCV 5. They return Hough lines in different array shapes, and the code handles both.

## Project structure

```
Lane-Detection/
├── lane_detection.py   # the pipeline: edges, ROI, Hough, averaging, tracking
├── Lanes_Video.py      # video runner with FPS counter and --benchmark mode
├── Lanes_Image.py      # single-image runner
├── test2.mp4           # sample dashcam video
├── test_image.jpg      # sample frame
├── example_output.jpg  # the image at the top of this README
└── requirements.txt
```

## Limitations

- **Straight lanes only:** each lane is a straight line, so sharp curves are approximated.
- **Fixed region of interest:** the triangle is tuned for a 1280×720 camera mounted like the one in the sample video. Other cameras need it adjusted in `region_of_interest()`.
- **Fixed thresholds:** Canny and Hough parameters are hand-tuned. Night driving, rain or worn paint would need adaptive thresholds or a learned model.

## License

MIT. See [LICENSE](LICENSE).

## Author

Yathartha Ghosh · [GitHub](https://github.com/YatharthaGhosh) · [Portfolio](https://yatharthaghosh.netlify.app)

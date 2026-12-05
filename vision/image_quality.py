import cv2
import numpy as np


class ImageQualityAnalyzer:

    def __init__(
        self,
        dark_threshold=40,
        bright_threshold=220,
        blur_threshold=60
    ):
        self.dark_threshold = dark_threshold
        self.bright_threshold = bright_threshold
        self.blur_threshold = blur_threshold

    def analyze(self, frame):

        gray = cv2.cvtColor(
            frame, cv2.COLOR_BGR2GRAY
        )

        brightness = float(np.mean(gray))

        sharpness = float(
            cv2.Laplacian(gray, cv2.CV_64F).var()
        )

        if brightness < self.dark_threshold:
            status = "TOO DARK"

        elif brightness > self.bright_threshold:
            status = "TOO BRIGHT"

        elif sharpness < self.blur_threshold:
            status = "BLURRY"

        else:
            status = "GOOD"

        return {
            "status": status,
            "brightness": brightness,
            "sharpness": sharpness,
            "usable": status == "GOOD"
        }
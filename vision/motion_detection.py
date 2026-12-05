import cv2
import numpy as np


class MotionDetector:

    def __init__(self, threshold=25, min_motion=0.5):
        self.previous_frame = None
        self.threshold = threshold
        self.min_motion = min_motion

    def detect(self, frame):

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        if self.previous_frame is None:
            self.previous_frame = gray
            return False, 0.0, []

        difference = cv2.absdiff(
            self.previous_frame, gray
        )

        _, mask = cv2.threshold(
            difference,
            self.threshold,
            255,
            cv2.THRESH_BINARY
        )

        mask = cv2.dilate(mask, None, iterations=2)

        motion_score = (
            np.count_nonzero(mask) / mask.size
        ) * 100

        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        boxes = []

        for contour in contours:

            if cv2.contourArea(contour) < 500:
                continue

            boxes.append(cv2.boundingRect(contour))

        self.previous_frame = gray

        motion_detected = motion_score >= self.min_motion

        return motion_detected, motion_score, boxes
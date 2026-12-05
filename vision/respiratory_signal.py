import cv2
import time
import numpy as np

from collections import deque


class RespiratoryMotionAnalyzer:

    def __init__(self, window_seconds=20):

        self.window_seconds = window_seconds

        self.previous_frame = None

        self.samples = deque()
        self.timestamps = deque()

        self.last_result = None

    def reset(self):

        self.previous_frame = None

        self.samples.clear()
        self.timestamps.clear()

        self.last_result = None

    def empty_result(self, status):

        return {
            "status": status,
            "signal": [],
            "motion": None,
            "samples": 0,
            "stale": True
        }

    def update(self, frame, enabled=True):

        now = time.monotonic()

        if not enabled:

            if self.last_result is not None:

                return {
                    **self.last_result,
                    "status": "PAUSED",
                    "stale": True
                }

            return self.empty_result("UNAVAILABLE")

        if frame is None or frame.size == 0:

            self.reset()

            return self.empty_result("INVALID ROI")

        if (
            self.timestamps
            and now - self.timestamps[-1] > 0.5
        ):

            self.reset()

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        gray = cv2.resize(
            gray,
            (160, 120)
        )

        gray = cv2.GaussianBlur(
            gray,
            (5, 5),
            0
        )

        if self.previous_frame is None:

            self.previous_frame = gray

            return self.empty_result("COLLECTING")

        flow = cv2.calcOpticalFlowFarneback(
            self.previous_frame,
            gray,
            None,
            0.5,
            3,
            15,
            3,
            5,
            1.2,
            0
        )

        vertical_motion = float(
            np.median(flow[:, :, 1])
        )

        self.previous_frame = gray

        self.samples.append(vertical_motion)
        self.timestamps.append(now)

        while (
            self.timestamps
            and now - self.timestamps[0]
            > self.window_seconds
        ):

            self.timestamps.popleft()
            self.samples.popleft()

        self.last_result = {
            "status": "EXPERIMENTAL MOTION",
            "signal": list(self.samples),
            "motion": vertical_motion,
            "samples": len(self.samples),
            "stale": False,
            "signal_timestamp": now
        }

        return self.last_result
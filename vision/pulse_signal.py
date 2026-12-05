import time
import numpy as np

from collections import deque
from scipy.signal import butter, sosfiltfilt


class PulseSignalAnalyzer:

    def __init__(self, window_seconds=20):

        self.window_seconds = window_seconds

        self.samples = deque()
        self.timestamps = deque()

        self.last_analysis = 0
        self.last_result = None

    def reset(self):

        self.samples.clear()
        self.timestamps.clear()

        self.last_result = None
        self.last_analysis = 0

    def empty_result(self, status):

        return {
            "status": status,
            "signal": [],
            "samples": len(self.samples),
            "quality": 0.0,
            "sampling_rate": 0.0,
            "stale": True
        }

    def update(self, frame, enabled=True):

        now = time.monotonic()

        # Pause when image conditions are unsuitable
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

        # Reset after a long sampling interruption
        if (
            self.timestamps
            and now - self.timestamps[-1] > 0.5
        ):

            self.reset()

        # Extract green channel
        green_mean = float(
            np.mean(frame[:, :, 1])
        )

        self.samples.append(green_mean)
        self.timestamps.append(now)

        # Keep the latest 20 seconds
        while (
            self.timestamps
            and now - self.timestamps[0]
            > self.window_seconds
        ):

            self.timestamps.popleft()
            self.samples.popleft()

        if len(self.samples) < 60:

            return self.empty_result("COLLECTING")

        duration = (
            self.timestamps[-1]
            - self.timestamps[0]
        )

        if duration < 5:

            return self.empty_result("COLLECTING")

        # Filter once per second
        if (
            self.last_result is not None
            and now - self.last_analysis < 1.0
        ):

            return self.last_result

        self.last_analysis = now

        timestamps = np.array(
            self.timestamps,
            dtype=float
        )

        raw_signal = np.array(
            self.samples,
            dtype=float
        )

        sampling_rate = (
            (len(timestamps) - 1) / duration
        )

        if (
            sampling_rate < 10
            or np.max(np.diff(timestamps)) > 0.5
        ):

            self.last_result = self.empty_result(
                "LOW SAMPLING QUALITY"
            )

            return self.last_result

        uniform_time = np.linspace(
            timestamps[0],
            timestamps[-1],
            len(timestamps)
        )

        signal = np.interp(
            uniform_time,
            timestamps,
            raw_signal
        )

        signal = signal - np.mean(signal)

        # Experimental adult optical signal filter
        sos = butter(
            3,
            [0.7, 3.0],
            btype="bandpass",
            fs=sampling_rate,
            output="sos"
        )

        filtered = sosfiltfilt(sos, signal)

        total_energy = np.sum(signal ** 2)
        filtered_energy = np.sum(filtered ** 2)

        quality = float(
            np.clip(
                filtered_energy / (total_energy + 1e-8),
                0,
                1
            )
        )

        if total_energy < 1e-6:

            status = "NO USABLE SIGNAL"
            graph_signal = []

        elif quality < 0.3:

            status = "WEAK OPTICAL SIGNAL"
            graph_signal = filtered.tolist()

        else:

            status = "EXPERIMENTAL SIGNAL"
            graph_signal = filtered.tolist()

        self.last_result = {
            "status": status,
            "signal": graph_signal,
            "samples": len(self.samples),
            "quality": quality,
            "sampling_rate": sampling_rate,
            "stale": False,
            "signal_timestamp": now
        }

        return self.last_result
from collections import deque


class AdaptiveModeEngine:

    def __init__(self):

        self.brightness_history = deque(maxlen=30)

        self.mode = "INITIALIZING"

    def evaluate(self, quality, motion_score):

        brightness = quality["brightness"]

        self.brightness_history.append(brightness)

        average_brightness = (
            sum(self.brightness_history)
            / len(self.brightness_history)
        )

        # Hysteresis prevents rapid mode switching
        if average_brightness < 50:
            self.mode = "NIGHT"

        elif average_brightness > 70:
            self.mode = "DAY"

        elif self.mode == "INITIALIZING":
            self.mode = "DAY" if average_brightness >= 60 else "NIGHT"

        # Processing configuration
        if self.mode == "DAY":

            analysis_width = 640
            pulse_enabled = (
                quality["usable"]
                and motion_score < 1.5
                and 70 <= brightness <= 200
            )

        else:

            analysis_width = 320
            pulse_enabled = False

        return {
            "mode": self.mode,
            "average_brightness": average_brightness,
            "analysis_width": analysis_width,
            "pulse_enabled": pulse_enabled,
            "motion_enabled": quality["usable"],
            "visual_assessment": quality["usable"],
            "min_interval": 1.0,
            "max_interval": 5.0
        }
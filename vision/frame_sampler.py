import time


class AdaptiveFrameSampler:

    def __init__(
        self,
        motion_threshold=1.5,
        min_interval=1.0,
        max_interval=5.0
    ):
        self.motion_threshold = motion_threshold
        self.min_interval = min_interval
        self.max_interval = max_interval

        self.last_sent = None

        self.total_frames = 0
        self.sent_frames = 0
        self.skipped_frames = 0

        self.last_reason = "WAITING"

    def evaluate(self, motion_score, quality):

        self.total_frames += 1
        now = time.monotonic()

        if not quality["usable"]:
            self.skipped_frames += 1
            self.last_reason = "POOR IMAGE QUALITY"
            return False, self.last_reason

        if self.last_sent is None:
            return self.send(now, "INITIAL CHECK")

        elapsed = now - self.last_sent

        if elapsed >= self.max_interval:
            return self.send(now, "PERIODIC CHECK")

        if (
            motion_score >= self.motion_threshold
            and elapsed >= self.min_interval
        ):
            return self.send(now, "MOTION TRIGGER")

        self.skipped_frames += 1

        return False, "FRAME SKIPPED"

    def send(self, now, reason):

        self.last_sent = now
        self.sent_frames += 1
        self.last_reason = reason

        return True, reason

    def reset_timer(self):
        self.last_sent = None

    def get_stats(self):

        reduction = 0.0

        if self.total_frames > 0:
            reduction = (
                self.skipped_frames / self.total_frames
            ) * 100

        return {
            "total_frames": self.total_frames,
            "sent_frames": self.sent_frames,
            "skipped_frames": self.skipped_frames,
            "reduction": reduction
        }
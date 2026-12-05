import cv2


class ROITracker:

    def __init__(self):
        self.roi = None

    def select(self, frame):

        x, y, w, h = cv2.selectROI(
            "Select Monitoring Area",
            frame,
            showCrosshair=True,
            fromCenter=False
        )

        cv2.destroyWindow("Select Monitoring Area")

        if w > 0 and h > 0:
            self.roi = (x, y, w, h)

        return self.roi

    def crop(self, frame):

        if self.roi is None:
            return frame

        x, y, w, h = self.roi

        return frame[y:y+h, x:x+w]

    def draw(self, frame):

        if self.roi is None:
            return frame

        x, y, w, h = self.roi

        cv2.rectangle(
            frame,
            (x, y),
            (x+w, y+h),
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            "Monitoring Area",
            (x, max(20, y-10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

        return frame

    def reset(self):
        self.roi = None
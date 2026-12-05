import cv2
import requests
import time

from config import (
    VLM_API_URL,
    VLM_TIMEOUT,
    JPEG_QUALITY,
    MOCK_VLM
)


class VLMClient:

    def __init__(self):
        self.total_requests = 0
        self.successful_requests = 0
        self.failed_requests = 0
        self.mock_requests = 0
        self.last_latency = 0.0

    def analyze(self, frame, motion_score, reason):

        self.total_requests += 1
        start = time.perf_counter()

        try:

            if MOCK_VLM:

                self.mock_requests += 1

                return {
                    "status": "mock",
                    "face_visibility": "unknown",
                    "body_position": "unknown",
                    "obstruction": "unknown",
                    "assessment_uncertain": True,
                    "message": "Mock mode - no real AI assessment"
                }

            success, encoded = cv2.imencode(
                ".jpg",
                frame,
                [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY]
            )

            if not success:
                raise ValueError("Image encoding failed.")

            response = requests.post(
                VLM_API_URL,
                files={
                    "image": (
                        "frame.jpg",
                        encoded.tobytes(),
                        "image/jpeg"
                    )
                },
                data={
                    "motion_score": str(motion_score),
                    "trigger_reason": reason
                },
                timeout=VLM_TIMEOUT
            )

            response.raise_for_status()

            result = response.json()

            if not isinstance(result, dict):
                raise ValueError("Invalid response format")

            self.successful_requests += 1

            return result

        except (requests.RequestException, ValueError) as error:

            self.failed_requests += 1

            return {
                "status": "error",
                "face_visibility": "unknown",
                "body_position": "unknown",
                "obstruction": "unknown",
                "assessment_uncertain": True,
                "message": str(error)
            }

        finally:

            self.last_latency = (
                time.perf_counter() - start
            )

    def get_stats(self):

        return {
            "total_requests": self.total_requests,
            "successful_requests": self.successful_requests,
            "failed_requests": self.failed_requests,
            "mock_requests": self.mock_requests,
            "last_latency": self.last_latency
        }
import time


class FusionEngine:

    def evaluate(
        self,
        quality,
        motion_score,
        pulse,
        respiratory,
        sensors,
        vlm=None
    ):

        observations = []
        limitations = []

        # Computer Vision
        if not quality.get("usable", False):

            observations.append(
                "Camera image unavailable for assessment"
            )

        # Optical signal
        if (
            pulse.get("stale", True)
            or pulse.get("status")
            != "EXPERIMENTAL SIGNAL"
        ):

            limitations.append(
                "Usable optical signal unavailable"
            )

        # Chest motion
        if (
            respiratory.get("stale", True)
            or not respiratory.get("signal")
        ):

            limitations.append(
                "Current chest motion signal unavailable"
            )

        # Sensor simulation
        sensor_changes = []

        if sensors.get("source") == "SIMULATED":

            limitations.append(
                "Physical sensor readings are simulated"
            )

            scenario = sensors.get("scenario")

            if scenario in (
                "temperature_change",
                "multiple_changes"
            ):

                sensor_changes.append(
                    "Simulated temperature change"
                )

            if scenario in (
                "conductance_change",
                "multiple_changes"
            ):

                sensor_changes.append(
                    "Simulated skin conductance change"
                )

            if scenario == "multiple_changes":

                sensor_changes.append(
                    "Simulated heart rate change"
                )

        # VLM observations
        if vlm is None:

            limitations.append(
                "VLM assessment unavailable"
            )

        elif vlm.get("status") in ("mock", "error"):

            limitations.append(
                "Real VLM assessment unavailable"
            )

        elif vlm.get("assessment_uncertain", True):

            limitations.append(
                "VLM result uncertain"
            )

        else:

            visibility = vlm.get(
                "face_visibility", "unknown"
            )

            if visibility in (
                "covered",
                "partially_covered",
                "fully_covered"
            ):

                observations.append(
                    "Possible face obstruction"
                )

            if visibility == "unknown":

                limitations.append(
                    "Face visibility unknown"
                )

        # Never cancel a visual observation
        # because another data source looks normal.
        if observations:

            status = "CHECK REQUIRED"

        elif sensor_changes:

            status = "SIMULATED SENSOR EVENT"

        elif limitations:

            status = "ASSESSMENT LIMITED"

        else:

            status = "OBSERVATION COMPLETE"

        return {
            "timestamp": time.time(),
            "status": status,
            "observations": observations,
            "limitations": limitations,
            "sensor_changes": sensor_changes,
            "motion_score": motion_score,
            "optical_status": pulse["status"],
            "chest_status": respiratory["status"],
            "sensors": sensors,
            "vlm": vlm,
            "medical_device": False
        }
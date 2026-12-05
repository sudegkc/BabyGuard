import json
import os
import time


class StateExporter:

    def __init__(
        self,
        filename="monitoring_state.json",
        interval=1.0
    ):

        self.filename = filename
        self.interval = interval
        self.last_export = 0

    def export(self, data):

        now = time.monotonic()

        if now - self.last_export < self.interval:
            return

        temp_file = self.filename + ".tmp"

        with open(temp_file, "w") as file:

            json.dump(
                data,
                file,
                indent=2,
                allow_nan=False
            )

        os.replace(temp_file, self.filename)

        self.last_export = now
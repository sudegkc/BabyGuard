import time


class SensorSimulator:

    def __init__(self):
        self.scenario = "baseline"

        self.scenarios = {
            "baseline": {
                "heart_rate": 120,
                "temperature": 36.7,
                "skin_conductance": 2.0
            },

            "temperature_change": {
                "heart_rate": 120,
                "temperature": 38.2,
                "skin_conductance": 2.0
            },

            "conductance_change": {
                "heart_rate": 120,
                "temperature": 36.7,
                "skin_conductance": 5.5
            },

            "multiple_changes": {
                "heart_rate": 155,
                "temperature": 38.2,
                "skin_conductance": 5.5
            }
        }

    def set_scenario(self, scenario):

        if scenario not in self.scenarios:
            raise ValueError("Unknown scenario")

        self.scenario = scenario

    def read(self):

        return {
            **self.scenarios[self.scenario],
            "scenario": self.scenario,
            "source": "SIMULATED",
            "timestamp": time.time(),
            "clinically_validated": False
        }
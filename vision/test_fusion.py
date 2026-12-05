import json

from sensor_simulator import SensorSimulator
from fusion_engine import FusionEngine


simulator = SensorSimulator()
fusion = FusionEngine()

quality = {
    "usable": True
}

pulse = {
    "status": "EXPERIMENTAL SIGNAL",
    "stale": False
}

respiratory = {
    "status": "EXPERIMENTAL MOTION",
    "signal": [0.1, 0.2, 0.1],
    "stale": False
}

vlm = {
    "status": "mock",
    "assessment_uncertain": True
}


for scenario in simulator.scenarios:

    simulator.set_scenario(scenario)

    result = fusion.evaluate(
        quality=quality,
        motion_score=0.5,
        pulse=pulse,
        respiratory=respiratory,
        sensors=simulator.read(),
        vlm=vlm
    )

    print("\n---", scenario, "---")

    print(json.dumps(result, indent=2))
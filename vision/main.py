import cv2
import time
import json

from concurrent.futures import ThreadPoolExecutor

from camera import Camera
from config import WINDOW_NAME
from motion_detection import MotionDetector
from image_quality import ImageQualityAnalyzer
from roi_tracker import ROITracker
from frame_sampler import AdaptiveFrameSampler
from vlm_client import VLMClient
from adaptive_mode import AdaptiveModeEngine
from pulse_signal import PulseSignalAnalyzer
from respiratory_signal import RespiratoryMotionAnalyzer
from signal_graph import draw_signal_graph

from sensor_simulator import SensorSimulator
from fusion_engine import FusionEngine
from performance_monitor import PerformanceMonitor
from state_exporter import StateExporter


def draw_roi(frame, tracker, name, color):

    if tracker.roi is None:
        return

    x, y, w, h = tracker.roi

    cv2.rectangle(
        frame,
        (x, y),
        (x + w, y + h),
        color,
        2
    )

    cv2.putText(
        frame,
        name,
        (x, max(20, y - 10)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        color,
        2
    )


def main():

    camera = Camera()

    detector = MotionDetector()
    face_detector = MotionDetector()

    quality_analyzer = ImageQualityAnalyzer()
    sampler = AdaptiveFrameSampler()
    mode_engine = AdaptiveModeEngine()

    monitor_roi = ROITracker()
    face_roi = ROITracker()
    chest_roi = ROITracker()

    pulse_analyzer = PulseSignalAnalyzer()
    respiratory_analyzer = RespiratoryMotionAnalyzer()

    vlm_client = VLMClient()

    sensor_simulator = SensorSimulator()
    fusion_engine = FusionEngine()

    performance = PerformanceMonitor()
    exporter = StateExporter()

    executor = ThreadPoolExecutor(max_workers=1)

    pending_request = None
    latest_vlm = None
    latest_vlm_time = None
    last_analysis = "WAITING"

    previous_time = time.perf_counter()
    previous_size = None

    last_pulse_signal = []
    last_pulse_time = None

    last_chest_signal = []
    last_chest_time = None

    roi_generation = 0
    request_generation = 0

    busy_skips = 0
    actual_requests = 0

    adaptive_enabled = True

    white = (255, 255, 255)
    yellow = (0, 215, 255)
    blue = (255, 150, 0)
    green = (0, 255, 0)
    orange = (0, 165, 255)
    red = (0, 0, 255)

    try:

        camera.start()

        while True:

            success, frame = camera.read()

            if not success:
                print("[WARNING] Camera unavailable.")
                break

            loop_start = time.perf_counter()

            frame = cv2.flip(frame, 1)

            elapsed = loop_start - previous_time
            fps = 1 / elapsed if elapsed > 0 else 0
            previous_time = loop_start

            # ==========================
            # GENERAL COMPUTER VISION
            # ==========================

            analysis_frame = monitor_roi.crop(frame)

            quality = quality_analyzer.analyze(
                analysis_frame
            )

            mode = mode_engine.evaluate(quality, 0)

            height, width = analysis_frame.shape[:2]

            target_width = (
                min(width, mode["analysis_width"])
                if adaptive_enabled else width
            )

            target_height = max(
                1,
                int(height * target_width / width)
            )

            processing_frame = cv2.resize(
                analysis_frame,
                (target_width, target_height)
            )

            if processing_frame.shape[:2] != previous_size:

                detector = MotionDetector()
                previous_size = processing_frame.shape[:2]

            motion, score, boxes = detector.detect(
                processing_frame
            )

            # ==========================
            # OPTICAL SIGNAL
            # ==========================

            face_frame = face_roi.crop(frame)

            face_motion_score = 0.0

            if face_roi.roi is None:

                pulse_reason = "SELECT FACE WITH F"

            else:

                face_quality = quality_analyzer.analyze(
                    face_frame
                )

                _, face_motion_score, _ = (
                    face_detector.detect(face_frame)
                )

                if mode["mode"] != "DAY":

                    pulse_reason = "LOW LIGHT"

                elif not face_quality["usable"]:

                    pulse_reason = face_quality["status"]

                elif face_motion_score >= 5.0:

                    pulse_reason = "FACE MOVING"

                else:

                    pulse_reason = "COLLECTION ENABLED"

            pulse_result = pulse_analyzer.update(
                face_frame,
                enabled=(
                    pulse_reason == "COLLECTION ENABLED"
                )
            )

            # ==========================
            # CHEST MOTION
            # ==========================

            chest_frame = chest_roi.crop(frame)

            chest_available = False

            if chest_roi.roi is not None:

                chest_quality = quality_analyzer.analyze(
                    chest_frame
                )

                chest_available = chest_quality["usable"]

            chest_result = respiratory_analyzer.update(
                chest_frame,
                enabled=chest_available
            )

            # ==========================
            # SENSOR SIMULATION
            # ==========================

            sensors = sensor_simulator.read()

            # ==========================
            # FRAME SAMPLING
            # ==========================

            sampler.min_interval = mode["min_interval"]
            sampler.max_interval = mode["max_interval"]

            should_send, reason = sampler.evaluate(
                score,
                quality
            )

            # Baseline requests every usable frame
            # subject to the same worker capacity.

            if not adaptive_enabled:

                should_send = quality["usable"]
                reason = "BASELINE"

            # ==========================
            # VLM RESPONSE
            # ==========================

            if (
                pending_request is not None
                and pending_request.done()
            ):

                try:

                    result = pending_request.result()

                    if request_generation == roi_generation:

                        latest_vlm = result
                        latest_vlm_time = time.monotonic()

                        last_analysis = str(
                            result.get("status", "UNKNOWN")
                        ).upper()

                        print("[VLM RESULT]", result)

                except Exception as error:

                    latest_vlm = None
                    latest_vlm_time = None
                    last_analysis = "ERROR"

                    print("[VLM ERROR]", error)

                pending_request = None

            # ==========================
            # VLM REQUEST
            # ==========================

            if should_send:

                if pending_request is None:

                    request_generation = roi_generation

                    pending_request = executor.submit(
                        vlm_client.analyze,
                        analysis_frame.copy(),
                        score,
                        reason
                    )

                    actual_requests += 1

                    last_analysis = "PROCESSING"

                else:

                    busy_skips += 1

            # Do not use old VLM results as current data

            valid_vlm = None

            if (
                latest_vlm_time is not None
                and time.monotonic() - latest_vlm_time <= 10
                and quality["usable"]
            ):

                valid_vlm = latest_vlm

            # ==========================
            # FUSION ENGINE
            # ==========================

            fusion_result = fusion_engine.evaluate(
                quality=quality,
                motion_score=score,
                pulse=pulse_result,
                respiratory=chest_result,
                sensors=sensors,
                vlm=valid_vlm
            )

            # Preserve obstruction observations
            # even if the VLM is uncertain.

            if valid_vlm is not None:

                visibility = valid_vlm.get(
                    "face_visibility", "unknown"
                )

                if visibility in (
                    "covered",
                    "partially_covered",
                    "fully_covered"
                ):

                    observation = "Possible face obstruction"

                    if observation not in fusion_result["observations"]:

                        fusion_result["observations"].append(
                            observation
                        )

                    fusion_result["status"] = "CHECK REQUIRED"

            # ==========================
            # SIGNAL GRAPHS
            # ==========================

            pulse_fresh = (
                bool(pulse_result["signal"])
                and not pulse_result.get("stale", True)
            )

            if pulse_fresh:

                last_pulse_signal = pulse_result["signal"]

                last_pulse_time = pulse_result.get(
                    "signal_timestamp",
                    time.monotonic()
                )

            pulse_title = (
                "Optical - " + pulse_result["status"]
            )

            if not pulse_fresh and last_pulse_time is not None:

                age = time.monotonic() - last_pulse_time

                pulse_title = f"LAST Optical - {age:.1f}s old"

            chest_fresh = (
                bool(chest_result["signal"])
                and not chest_result.get("stale", True)
            )

            if chest_fresh:

                last_chest_signal = chest_result["signal"]

                last_chest_time = chest_result.get(
                    "signal_timestamp",
                    time.monotonic()
                )

            chest_title = (
                "Chest - " + chest_result["status"]
            )

            if not chest_fresh and last_chest_time is not None:

                age = time.monotonic() - last_chest_time

                chest_title = f"LAST Chest - {age:.1f}s old"

            pulse_graph = draw_signal_graph(
                last_pulse_signal,
                title=pulse_title
            )

            chest_graph = draw_signal_graph(
                last_chest_signal,
                title=chest_title
            )

            # ==========================
            # DISPLAY REGIONS
            # ==========================

            display_frame = frame.copy()

            draw_roi(
                display_frame,
                monitor_roi,
                "Monitor",
                green
            )

            draw_roi(
                display_frame,
                face_roi,
                "Face",
                yellow
            )

            draw_roi(
                display_frame,
                chest_roi,
                "Chest",
                blue
            )

            offset_x = 0
            offset_y = 0

            if monitor_roi.roi is not None:

                offset_x = monitor_roi.roi[0]
                offset_y = monitor_roi.roi[1]

            scale_x = width / target_width
            scale_y = height / target_height

            for x, y, w, h in boxes:

                cv2.rectangle(
                    display_frame,
                    (
                        int(x * scale_x) + offset_x,
                        int(y * scale_y) + offset_y
                    ),
                    (
                        int((x + w) * scale_x) + offset_x,
                        int((y + h) * scale_y) + offset_y
                    ),
                    orange,
                    2
                )

            # ==========================
            # PERFORMANCE METRICS
            # ==========================

            processing_ms = (
                time.perf_counter() - loop_start
            ) * 1000

            metrics = performance.update(
                fps,
                processing_ms
            )

            stats = sampler.get_stats()

            actual_reduction = 100 * (
                1 - actual_requests /
                max(1, performance.frames)
            )

            # ==========================
            # FRONTEND JSON
            # ==========================

            state = {
                "timestamp": time.time(),
                "prototype": True,
                "mode": mode["mode"],
                "optimization": (
                    "ADAPTIVE"
                    if adaptive_enabled
                    else "BASELINE"
                ),
                "quality": quality,
                "motion_score": score,
                "optical": pulse_result,
                "chest_motion": chest_result,
                "fusion": fusion_result,
                "performance": metrics,
                "vlm": {
                    "status": last_analysis,
                    "submitted_requests": actual_requests,
                    "busy_skips": busy_skips,
                    "candidate_stats": stats,
                    "request_reduction_percent": round(
                        actual_reduction, 2
                    )
                }
            }

            exporter.export(state)

            # ==========================
            # DASHBOARD
            # ==========================

            fusion_status = fusion_result["status"]

            fusion_color = (
                red
                if fusion_status == "CHECK REQUIRED"
                else orange
            )

            labels = [

                ("BabyGuard - Research Prototype", white),

                (
                    f"Fusion: {fusion_status}",
                    fusion_color
                ),

                (
                    "Optimization: " +
                    ("ADAPTIVE" if adaptive_enabled else "BASELINE"),
                    yellow
                ),

                (f"Mode: {mode['mode']}", yellow),

                (
                    f"Quality: {quality['status']}",
                    green if quality["usable"] else red
                ),

                (f"Brightness: {quality['brightness']:.1f}", white),

                (f"General Motion: {score:.2f}%", white),

                (f"Face Motion: {face_motion_score:.2f}%", yellow),

                (f"Optical: {pulse_result['status']}", yellow),

                (f"Pulse Input: {pulse_reason}", yellow),

                (f"Optical Samples: {pulse_result['samples']}", white),

                (
                    f"Optical Quality: {pulse_result.get('quality', 0):.2f}",
                    white
                ),

                (f"Chest: {chest_result['status']}", blue),

                (f"Chest Samples: {chest_result['samples']}", blue),

                ("--- SIMULATED SENSORS ---", orange),

                (f"Scenario: {sensors['scenario']}", orange),

                (f"Heart Rate: {sensors['heart_rate']} BPM", orange),

                (f"Temperature: {sensors['temperature']} C", orange),

                (f"Conductance: {sensors['skin_conductance']} uS", orange),

                ("--- PERFORMANCE ---", white),

                (f"FPS: {fps:.1f}", white),

                (f"CPU: {metrics['cpu_percent']:.1f}%", white),

                (f"RAM: {metrics['ram_mb']:.1f} MB", white),

                (f"Processing: {processing_ms:.1f} ms", white),

                (f"VLM: {last_analysis}", yellow),

                (f"VLM Submitted: {actual_requests}", white),

                (f"Frames Not Submitted: {actual_reduction:.1f}%", green),

                ("R: Monitor | F: Face | B: Chest", white),

                ("1-4: Sensor Demo | T: Toggle Optimization", white),

                ("C: Clear | Q: Quit", white)
            ]

            display_height, display_width = (
                display_frame.shape[:2]
            )

            display_frame = cv2.copyMakeBorder(
                display_frame,
                0,
                max(0, 680 - display_height),
                0,
                460,
                cv2.BORDER_CONSTANT,
                value=(25, 30, 35)
            )

            for i, (text, color) in enumerate(labels):

                cv2.putText(
                    display_frame,
                    text,
                    (
                        display_width + 12,
                        20 + i * 22
                    ),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.47,
                    color,
                    1
                )

            cv2.imshow(WINDOW_NAME, display_frame)

            cv2.imshow(
                "BabyGuard - Optical Signal",
                pulse_graph
            )

            cv2.imshow(
                "BabyGuard - Chest Motion",
                chest_graph
            )

            # ==========================
            # KEYBOARD CONTROLS
            # ==========================

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):

                break

            elif key == ord("r"):

                monitor_roi.select(frame)

                detector = MotionDetector()
                previous_size = None

                sampler.reset_timer()

                roi_generation += 1
                latest_vlm = None
                latest_vlm_time = None
                last_analysis = "WAITING"

            elif key == ord("f"):

                face_roi.select(frame)

                face_detector = MotionDetector()
                pulse_analyzer.reset()

                last_pulse_signal = []
                last_pulse_time = None

            elif key == ord("b"):

                chest_roi.select(frame)

                respiratory_analyzer.reset()

                last_chest_signal = []
                last_chest_time = None

            elif key == ord("1"):

                sensor_simulator.set_scenario("baseline")

            elif key == ord("2"):

                sensor_simulator.set_scenario(
                    "temperature_change"
                )

            elif key == ord("3"):

                sensor_simulator.set_scenario(
                    "conductance_change"
                )

            elif key == ord("4"):

                sensor_simulator.set_scenario(
                    "multiple_changes"
                )

            elif key == ord("t"):

                adaptive_enabled = not adaptive_enabled

                detector = MotionDetector()
                previous_size = None
                sampler.reset_timer()

                print(
                    "[MODE]",
                    "ADAPTIVE"
                    if adaptive_enabled
                    else "BASELINE"
                )

            elif key == ord("c"):

                monitor_roi.reset()
                face_roi.reset()
                chest_roi.reset()

                detector = MotionDetector()
                face_detector = MotionDetector()

                previous_size = None

                pulse_analyzer.reset()
                respiratory_analyzer.reset()

                sampler.reset_timer()

                last_pulse_signal = []
                last_pulse_time = None

                last_chest_signal = []
                last_chest_time = None

                roi_generation += 1

                latest_vlm = None
                latest_vlm_time = None
                last_analysis = "WAITING"

    except KeyboardInterrupt:

        print("[BabyGuard] Stopped by user.")

    finally:

        camera.stop()
        cv2.destroyAllWindows()

        executor.shutdown(
            wait=True,
            cancel_futures=True
        )

        summary = {
            "performance": performance.summary(),
            "sampling": sampler.get_stats(),
            "vlm": vlm_client.get_stats(),
            "actual_requests": actual_requests,
            "busy_skips": busy_skips,
            "final_mode": (
                "adaptive"
                if adaptive_enabled
                else "baseline"
            )
        }

        filename = (
            f"benchmark_{int(time.time())}.json"
        )

        with open(filename, "w") as file:

            json.dump(summary, file, indent=2)

        print("\n--- FINAL BENCHMARK ---")

        print(json.dumps(summary, indent=2))

        print(f"\nSaved to {filename}")

        exporter.last_export = 0

        exporter.export({
            "timestamp": time.time(),
            "status": "STOPPED",
            "prototype": True
        })


if __name__ == "__main__":
    main()
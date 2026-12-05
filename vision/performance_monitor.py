import time
import psutil


class PerformanceMonitor:

    def __init__(self):

        self.process = psutil.Process()
        self.process.cpu_percent(interval=None)

        self.started_at = time.monotonic()
        self.last_update = self.started_at

        self.frames = 0

        self.cpu_history = []
        self.ram_history = []
        self.fps_history = []
        self.latency_history = []

        self.latest = {
            "cpu_percent": 0.0,
            "ram_mb": 0.0,
            "fps": 0.0,
            "processing_ms": 0.0
        }

    def update(self, fps, processing_ms):

        self.frames += 1

        self.fps_history.append(fps)
        self.latency_history.append(processing_ms)

        now = time.monotonic()

        if now - self.last_update >= 1.0:

            cpu = self.process.cpu_percent()
            ram = self.process.memory_info().rss / 1024**2

            self.cpu_history.append(cpu)
            self.ram_history.append(ram)

            self.latest = {
                "cpu_percent": round(cpu, 2),
                "ram_mb": round(ram, 2),
                "fps": round(fps, 2),
                "processing_ms": round(processing_ms, 2)
            }

            self.last_update = now

        return self.latest

    def summary(self):

        def average(values):
            return round(sum(values) / len(values), 2) if values else None

        return {
            "runtime_seconds": round(
                time.monotonic() - self.started_at, 2
            ),
            "total_frames": self.frames,
            "average_cpu_percent": average(self.cpu_history),
            "average_ram_mb": average(self.ram_history),
            "peak_ram_mb": round(max(self.ram_history), 2)
            if self.ram_history else None,
            "average_fps": average(self.fps_history),
            "average_processing_ms": average(self.latency_history)
        }
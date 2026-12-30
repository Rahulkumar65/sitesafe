import json, os, time
from collections import deque
import cv2
from kafka import KafkaProducer
from ultralytics import YOLO

class HelmetDetector:
    """Runs the model on one frame."""
    def __init__(self, weights: str, conf: float = 0.5):
        self.model, self.conf = YOLO(weights), conf

    def missing_helmets(self, frame) -> int:
        result = self.model(frame, conf=self.conf, verbose=False)[0]
        return sum(result.names[int(c)] == "no_helmet" for c in result.boxes.cls)

class ViolationFilter:
    """Sliding window: alert only if most recent frames agree, with a cooldown."""
    def __init__(self, size=10, needed=7, cooldown=30.0):
        self.window, self.needed = deque(maxlen=size), needed
        self.cooldown, self.last = cooldown, float("-inf")
        self.total = 0

    def update(self, violated: bool, now: float) -> bool:
        if len(self.window) == self.window.maxlen:
            self.total -= self.window[0]
        self.window.append(violated)
        self.total += violated
        if self.total >= self.needed and now - self.last >= self.cooldown:
            self.last = now
            return True
        return False

def main():
    camera = os.getenv("CAMERA_ID", "gate-1")
    detector = HelmetDetector(os.getenv("WEIGHTS", "best.pt"))
    alerts = ViolationFilter()
    producer = KafkaProducer(
        bootstrap_servers=os.getenv("KAFKA_BROKER", "localhost:9092"),
        value_serializer=lambda v: json.dumps(v).encode())
    video = cv2.VideoCapture(os.getenv("SOURCE", "data/site.mp4"))
    n = 0
    while True:
        ok, frame = video.read()
        if not ok:
            break
        n += 1
        if n % 3:  # skip frames to reduce inference load
            continue
        count = detector.missing_helmets(frame)
        if alerts.update(count > 0, time.monotonic()):
            producer.send("violations", key=camera.encode(),
                          value={"camera": camera, "count": count, "time": time.time()})
    producer.flush()
    video.release()

if __name__ == "__main__":
    main()

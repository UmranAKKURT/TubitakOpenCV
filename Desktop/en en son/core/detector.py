from ultralytics import YOLO
import config


class PeopleDetector:
    def __init__(self):
        print(f"YOLO Modeli Yükleniyor: {config.MODEL_PATH}...")
        self.model = YOLO(config.MODEL_PATH, task="detect")

    def detect_and_track(self, frame):
        if frame is None or frame.size == 0:
            return []

        results = self.model.track(
            source=frame,
            conf=config.CONF_THRESHOLD,
            persist=True,
            verbose=False,
            classes=[0],
            tracker="bytetrack.yaml",
            imgsz=320
        )

        return results

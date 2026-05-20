import time
from ultralytics import YOLO

class AnalysisAgent:
    def __init__(self):
        print("Brain: Loading AI Model...")
        self.model = YOLO('yolov8s.pt')
        print("Brain: AI Model Ready!")

    def analyze_frame(self, frame):
        results = self.model(frame, verbose=False)
        return results[0]

if __name__ == "__main__":
    brain = AnalysisAgent()
    print("Brain is alive!")
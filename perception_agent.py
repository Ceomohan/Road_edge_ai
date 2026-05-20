import cv2

class PerceptionAgent:
    def __init__(self, source=0):
        self.cap = cv2.VideoCapture(source)
        if not self.cap.isOpened():
            self.find_working_camera()
        
    def find_working_camera(self):
        """Checks indices 0 through 3 for an active camera stream."""
        for index in range(0, 4):
            test_cap = cv2.VideoCapture(index)
            if test_cap.isOpened():
                ret, frame = test_cap.read()
                if ret:
                    print(f"Success: Webcamera found at index {index}")
                    self.cap = test_cap
                    return True
                test_cap.release()
        return False
        
    def get_clean_frame(self):
        if not self.cap.isOpened():
            if not self.find_working_camera(): return None
        ret, frame = self.cap.read()
        if not ret: return None
        resized = cv2.resize(frame, (640, 640))
        clean_frame = cv2.GaussianBlur(resized, (5, 5), 0)
        return clean_frame
from flask import Flask, render_template, Response, jsonify
import cv2
import os
from perception_agent import PerceptionAgent
from analysis_agent import AnalysisAgent
from infrastructure_agent import InfrastructureAgent
from communication_agent import CommunicationAgent

app = Flask(__name__)

# --- INITIALIZE AGENTS ---
# We initialize them here so they stay persistent in memory
eyes = PerceptionAgent()
brain = AnalysisAgent()
reporter = InfrastructureAgent()
comm_agent = CommunicationAgent()

is_running = False
current_alert = {"status": "SAFE", "color": "green", "distance": 0}

def generate_frames():
    global is_running, current_alert
    
    if not eyes.cap.isOpened():
        eyes.find_working_camera()

    while is_running:
        frame = eyes.get_clean_frame()
        if frame is None:
            eyes.find_working_camera()
            continue
        
        results = brain.analyze_frame(frame)
        temp_alert = {"status": "SAFE", "color": "green", "distance": 999}
        
        if results.boxes is not None:
            for box in results.boxes:
                label = results.names[int(box.cls)]
                
                if label in ['pothole', 'crack']:
                    reporter.report_damage(label)
                
                if label in ['car', 'truck', 'bus']:
                    x1, y1, x2, y2 = box.xyxy[0]
                    width = x2 - x1
                    dist = comm_agent.calculate_distance(width)
                    status = comm_agent.get_alert_status(dist)
                    
                    if dist < temp_alert['distance']:
                        color = "red" if dist <= 50 else "orange" if dist <= 100 else "green"
                        temp_alert = {"status": status, "color": color, "distance": round(dist, 1)}
        
        current_alert = temp_alert
        annotated_frame = results.plot()
        ret, buffer = cv2.imencode('.jpg', annotated_frame)
        if not ret: continue
            
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start')
def start():
    global is_running
    is_running = True
    return jsonify({"status": "Started"})

@app.route('/stop')
def stop():
    global is_running
    is_running = False
    return jsonify({"status": "Stopped"})

@app.route('/get_alerts')
def get_alerts():
    return jsonify(current_alert)

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/download_log')
def download_log():
    # Use absolute path to guarantee Windows finds the file locally
    log_path = os.path.abspath('road_damage_log.csv')
    if os.path.exists(log_path):
        os.startfile(log_path) # Opens file in Excel/Notepad locally
        return jsonify({"status": "Opening file"}), 200
    return jsonify({"status": "Log not found"}), 404

if __name__ == "__main__":
    # debug=False is required when loading heavy AI models like YOLO
    app.run(debug=False, port=5000, threaded=True)
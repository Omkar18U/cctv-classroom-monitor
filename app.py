import os
import cv2
from flask import Flask, render_template, Response, request, redirect, url_for, jsonify, session
from ultralytics import YOLO
import time
import json

# --- Initialization ---
app = Flask(__name__, template_folder='templates', static_folder='static')

# --- NEW: Session and Login ---
# A secret key is required to use sessions (which keep the user logged in)
app.secret_key = 'your_dummy_secret_key_123' 
# This is the dummy password. You can change "admin" to anything you want.
ADMIN_PASSWORD = "admin"

app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# --- Using the 's' (small) model for a balance of speed and accuracy ---
print("Loading YOLOv8s model... This is a good balance of speed and accuracy.")
model = YOLO('yolov8s.pt')
print("Model loaded successfully.")


# --- Global variable to hold the path of the uploaded video ---
video_path = None
# --- Global variable to hold analysis data ---
analysis_data = {
    "student_count": 0,
    "mobile_detected": 0,
    "misbehavior_detected": False,
    "alert": "None"
}

# --- Core Video Processing Function ---
def process_video():
    """
    Processes the video, runs detection, and yields frames for streaming.
    """
    global video_path, analysis_data
    # --- FIX: Removed session check from here, as it's already handled by the '/video_feed' route ---
    # if not session.get('logged_in'):  <-- REMOVED THIS LINE
    #     print("Unauthorized attempt to access video feed.")
    #     return

    if not video_path or not os.path.exists(video_path):
        print("Video path not set or file does not exist.")
        return

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error opening video file: {video_path}")
        return

    frame_count = 0
    while cap.isOpened():
        # --- FIX: Removed session check from here as well ---
        # if not session.get('logged_in'): <-- REMOVED THIS LINE
        #     print("User logged out. Stopping video stream.")
        #     break

        success, frame = cap.read()
        if not success:
            break
        
        frame_count += 1

        # --- AI Detection Logic ---
        results = model(frame, conf=0.11, classes=[0, 67]) # Detect only people (0) and phones (67)
        annotated_frame = results[0].plot() 

        # Reset counts
        current_students = 0
        current_mobiles = 0
        
        if results[0].boxes:
            class_indices = results[0].boxes.cls.tolist()
            for cls in class_indices:
                if cls == 0:
                    current_students += 1
                elif cls == 67:
                    current_mobiles += 1

        if frame_count % 30 == 0:
            print(f"Frame {frame_count}: Detected {current_students} people, {current_mobiles} phones.")

        # --- Business Logic ---
        analysis_data["student_count"] = current_students
        analysis_data["mobile_detected"] = current_mobiles
        analysis_data["misbehavior_detected"] = current_mobiles > 2

        # --- Alert Logic ---
        if analysis_data["mobile_detected"] > 0:
            analysis_data["alert"] = "ALERT: Mobile Phone Detected!"
            cv2.putText(annotated_frame, "ALERT: MOBILE DETECTED!", (10, 90), cv2.FONT_HERSHEY_TRIPLEX, 1, (0, 0, 255), 2)
        else:
            analysis_data["alert"] = "System Normal"

        cv2.putText(annotated_frame, f'Students: {analysis_data["student_count"]}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        # --- Encode and Stream ---
        ret, buffer = cv2.imencode('.jpg', annotated_frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        time.sleep(0.03) 

    cap.release()
    # --- NEW: Reset video_path when done so user can upload a new one ---
    video_path = None
    print("Video processing finished.")


# --- Flask Routes ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Handles the login page.
    GET: Shows the login form.
    POST: Checks the password and logs the user in.
    """
    global video_path
    video_path = None # Reset video path on login
    error = None
    if request.method == 'POST':
        if request.form['password'] == ADMIN_PASSWORD:
            session['logged_in'] = True # Set session for user
            return redirect(url_for('index'))
        else:
            error = 'Invalid password. Please try again.'
    
    # Show the login page (index.html will show login if not in session)
    return render_template('index.html', error=error) 


@app.route('/', methods=['GET', 'POST'])
def index():
    """
    This is the main app page (upload form and dashboard).
    It is protected and requires login.
    """
    global video_path
    # --- NEW: Check if user is logged in ---
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    # Handle the file upload (POST)
    if request.method == 'POST':
        if 'video' in request.files:
            file = request.files['video']
            if file.filename != '':
                filename = "uploaded_video.mp4" 
                path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(path)
                video_path = path
                # Redirect back to this same page to show the dashboard
                return redirect(url_for('index')) 
    
    # On GET, check if a video is ready to be processed
    video_ready = video_path is not None and os.path.exists(video_path)
    return render_template('index.html', show_app=True, video_ready=video_ready)


@app.route('/logout')
def logout():
    """Logs the user out by clearing the session."""
    session.pop('logged_in', None)
    return redirect(url_for('login'))


@app.route('/video_feed')
def video_feed():
    """Protected video feed route."""
    if not session.get('logged_in'):
        return "Unauthorized", 401
    return Response(process_video(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/stats')
def stats():
    """Protected stats route."""
    if not session.get('logged_in'):
        return jsonify({"error": "unauthorized"}), 401
    global analysis_data
    return jsonify(analysis_data)


# --- Main Execution ---
if __name__ == '__main__':
    app.run(debug=True)
import io
import time
from flask import Flask, Response, render_template
from picamera2 import Picamera2

app = Flask(__name__)

# --- Camera Setup ---
# This part will fail if no camera is connected.
pic2 = Picamera2()
# Configure the camera for video recording
video_config = pic2.create_video_configuration(main={"size": (640, 480)})
pic2.configure(video_config)
pic2.start()


def generate_frames():
    """Generator function to stream frames from the camera."""
    while True:
        # Capture a frame from the camera
        frame = pic2.capture_array()

        # Encode the frame as JPEG
        # To do this, we first need to get the raw frame data in a format
        # that can be easily converted. We'll use the capture_file method
        # to write to an in-memory buffer.
        buffer = io.BytesIO()
        pic2.capture_file(buffer, format='jpeg')
        frame_data = buffer.getvalue()

        # Yield the frame in the multipart format
        yield (b'--frame\r\n' \
               b'Content-Type: image/jpeg\r\n\r\n' + frame_data + b'\r\n')
        # Small delay to control the frame rate
        time.sleep(0.05) # Adjust for desired frame rate

@app.route('/')
def index():
    """Return the main page."""
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """Return the video stream."""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    # Run the app, accessible on the local network
    app.run(host='0.0.0.0', port=5000, debug=True)

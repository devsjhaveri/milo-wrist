import serial
import cv2
from google.cloud import vision
import os
import time
from motion import decide_command, DEADBAND
from homing import home_system

LOST_TIMEOUT = 3.0
SWEEP_STEP_TIME = 0.5

last_seen_time = None
sweep_index = 0
sweep_step_start = None

# credentials
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = '/Users/devjhaveri/Desktop/DevIsALodu/milo-vision-test/milo-vision-key.json'

# serial connection to Pico
ser = serial.Serial('/dev/tty.usbmodem101', 115200)
print('Connected to Pico: ' + ser.name)

# vision client and camera
client = vision.ImageAnnotatorClient()
cap = cv2.VideoCapture(0)
time.sleep(1)

# sweep pattern — command and duration pairs
sweep_pattern = [
    ('a', SWEEP_STEP_TIME),   # yaw left
    ('d', SWEEP_STEP_TIME),   # yaw right
    ('d', SWEEP_STEP_TIME),   # yaw right again past center
    ('a', SWEEP_STEP_TIME),   # back toward center
    ('w', SWEEP_STEP_TIME),   # pitch up
    ('s', SWEEP_STEP_TIME),   # pitch down
    ('s', SWEEP_STEP_TIME),   # pitch down again past center
    ('w', SWEEP_STEP_TIME),   # back toward center
]

def send(cmd):
    ser.write((cmd + '\n').encode())
    print(f'Sent: {cmd}')


home_system()

print('MILO Vision Control Running')
print('Press Q to quit')

while True:
    ret, frame = cap.read()
    if not ret:
        time.sleep(0.1)
        continue

    h, w = frame.shape[:2]
    image_center_x = w // 2
    image_center_y = h // 2

    _, buf = cv2.imencode('.jpg', frame)
    image = vision.Image(content=buf.tobytes())
    response = client.face_detection(image=image)

    # draw crosshair
    cv2.line(frame, (image_center_x - 30, image_center_y),
             (image_center_x + 30, image_center_y), (255, 255, 255), 2)
    cv2.line(frame, (image_center_x, image_center_y - 30),
             (image_center_x, image_center_y + 30), (255, 255, 255), 2)

    eyes_found = False

    for face in response.face_annotations:
        left_eye = None
        right_eye = None

        for landmark in face.landmarks:
            if landmark.type_ == vision.FaceAnnotation.Landmark.Type.LEFT_EYE:
                left_eye = landmark.position
            if landmark.type_ == vision.FaceAnnotation.Landmark.Type.RIGHT_EYE:
                right_eye = landmark.position

        if left_eye and right_eye:
            eyes_found = True

            eye_center_x = int((left_eye.x + right_eye.x) / 2)
            eye_center_y = int((left_eye.y + right_eye.y) / 2)

            x_offset = (eye_center_x - image_center_x) / (w / 2)
            y_offset = (eye_center_y - image_center_y) / (h / 2)

            # draw eye dots
            cv2.circle(frame, (int(left_eye.x), int(left_eye.y)),
                       5, (0, 255, 0), -1)
            cv2.circle(frame, (int(right_eye.x), int(right_eye.y)),
                       5, (0, 255, 0), -1)

            # draw eye midpoint
            cv2.circle(frame, (eye_center_x, eye_center_y),
                       8, (0, 0, 255), -1)

            # draw line from center to eyes
            cv2.line(frame, (image_center_x, image_center_y),
                     (eye_center_x, eye_center_y), (0, 255, 255), 2)

            # face bounding box
            vertices = face.bounding_poly.vertices
            cv2.rectangle(frame,
                         (vertices[0].x, vertices[0].y),
                         (vertices[2].x, vertices[2].y),
                         (255, 100, 0), 2)

            # offset label
            cv2.putText(frame,
                       f"x:{x_offset:.2f} y:{y_offset:.2f}",
                       (eye_center_x + 10, eye_center_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            # decide and send motor command
            cmd = decide_command(x_offset, y_offset)
            send(cmd)
            print(f"x_offset: {x_offset:.2f} | y_offset: {y_offset:.2f} | cmd: {cmd}")

    if eyes_found:
        last_seen_time = time.time()
        sweep_index = 0
        sweep_step_start = None

    else:
        now = time.time()
        if last_seen_time is None:
            last_seen_time = now
        time_lost = now - last_seen_time

        if time_lost < LOST_TIMEOUT:
            send('x')
            print(f"No face, waiting {time_lost:.1f}s...")
        else:
            if sweep_step_start is None:
                sweep_step_start = now
                print(f"Starting sweep step {sweep_index}")
            if now - sweep_step_start >= SWEEP_STEP_TIME:
                sweep_index = (sweep_index + 1) % len(sweep_pattern)
                sweep_step_start = now
                print(f"Sweep step {sweep_index}")
            cmd, _ = sweep_pattern[sweep_index]
            send(cmd)

    cv2.imshow('MILO Vision Control', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        send('x')
        break

    time.sleep(0.05)

cap.release()
cv2.destroyAllWindows()
ser.close()
print('Shutting down')
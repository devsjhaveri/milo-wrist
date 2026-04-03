import cv2
from google.cloud import vision
import os
import time

os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = '/Users/devjhaveri/Desktop/DevIsALodu/milo-vision-test/milo-vision-key.json'

client = vision.ImageAnnotatorClient()
cap = cv2.VideoCapture(0)
time.sleep(1)

print("MILO Eye Tracking Test Running")
print("Press Q to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to read frame, retrying...")
        time.sleep(0.1)
        continue

    h, w = frame.shape[:2]
    image_center_x = w // 2
    image_center_y = h // 2

    _, buf = cv2.imencode('.jpg', frame)
    image = vision.Image(content=buf.tobytes())
    response = client.face_detection(image=image)

    # draw center crosshair
    cv2.line(frame, (image_center_x - 30, image_center_y),
             (image_center_x + 30, image_center_y), (255, 255, 255), 2)
    cv2.line(frame, (image_center_x, image_center_y - 30),
             (image_center_x, image_center_y + 30), (255, 255, 255), 2)

    for face in response.face_annotations:

        left_eye = None
        right_eye = None

        for landmark in face.landmarks:
            if landmark.type_ == vision.FaceAnnotation.Landmark.Type.LEFT_EYE:
                left_eye = landmark.position
            if landmark.type_ == vision.FaceAnnotation.Landmark.Type.RIGHT_EYE:
                right_eye = landmark.position

        if left_eye and right_eye:
            eye_center_x = int((left_eye.x + right_eye.x) / 2)
            eye_center_y = int((left_eye.y + right_eye.y) / 2)

            x_offset = (eye_center_x - image_center_x) / (w / 2)
            y_offset = (eye_center_y - image_center_y) / (h / 2)

            # green dots on each eye
            cv2.circle(frame, (int(left_eye.x), int(left_eye.y)),
                       5, (0, 255, 0), -1)
            cv2.circle(frame, (int(right_eye.x), int(right_eye.y)),
                       5, (0, 255, 0), -1)

            # red dot at eye midpoint
            cv2.circle(frame, (eye_center_x, eye_center_y),
                       8, (0, 0, 255), -1)

            # yellow line from image center to eye midpoint
            cv2.line(frame, (image_center_x, image_center_y),
                     (eye_center_x, eye_center_y), (0, 255, 255), 2)

            # face bounding box
            vertices = face.bounding_poly.vertices
            cv2.rectangle(frame,
                         (vertices[0].x, vertices[0].y),
                         (vertices[2].x, vertices[2].y),
                         (255, 100, 0), 2)

            # offset label on screen
            cv2.putText(frame,
                       f"x:{x_offset:.2f} y:{y_offset:.2f}",
                       (eye_center_x + 10, eye_center_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            print(f"Eyes detected | x_offset: {x_offset:.2f} | "
                  f"y_offset: {y_offset:.2f} | "
                  f"confidence: {face.detection_confidence:.2f}")

    cv2.imshow('MILO Eye Tracking', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
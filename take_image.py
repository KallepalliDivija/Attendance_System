import cv2
import os
import csv

def take_images(enroll, name):
    if not enroll or not name:
        print("❌ Enrollment or Name is missing.")
        return

    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    cam = cv2.VideoCapture(0)

    if not cam.isOpened():
        print("❌ Unable to access the camera.")
        return

    folder = os.path.join("TrainingImage", f"{enroll}_{name}")
    os.makedirs(folder, exist_ok=True)

    count = 0
    print("📸 Starting image capture. Press 'q' to quit early.")
    
    while True:
        ret, frame = cam.read()
        if not ret:
            print("❌ Failed to read from camera.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            count += 1
            img_path = os.path.join(folder, f"{name}_{enroll}_{count}.jpg")
            cv2.imwrite(img_path, gray[y:y+h, x:x+w])
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            cv2.imshow("Capturing Images", frame)

        if cv2.waitKey(1) == ord('q') or count >= 80:
            break

    cam.release()
    cv2.destroyAllWindows()

    os.makedirs("StudentDetails", exist_ok=True)
    csv_file = "StudentDetails/studentdetails.csv"
    file_exists = os.path.isfile(csv_file)

    with open(csv_file, "a", newline='') as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(["Enrollment", "Name"])
        writer.writerow([enroll, name])

    print("✅ Images Saved Successfully.")

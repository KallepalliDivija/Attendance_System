import cv2
import os
import csv
from datetime import datetime
from tkinter import messagebox  # Import for popup

def get_current_slot():
    now = datetime.now().time()
    slots = [
        ("09:30", "10:00"),
        ("10:20", "11:10"),
        ("11:10", "12:10"),
        ("12:10", "13:00"),
        ("13:40", "14:30"),
        ("14:30", "15:20"),
        ("15:20", "16:10"),
        ("16:10", "17:00")
    ]
    for start, end in slots:
        if datetime.strptime(start, "%H:%M").time() <= now <= datetime.strptime(end, "%H:%M").time():
            return f"{start} - {end}"
    return None

def recognize_faces():
    model_path = "TrainingImageLabel/Trainer.yml"
    if not os.path.exists(model_path):
        messagebox.showerror("Model Missing", "❌ Trainer.yml file not found. Please train the model first.")
        return

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(model_path)

    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    cam = cv2.VideoCapture(0)
    font = cv2.FONT_HERSHEY_SIMPLEX

    students = {}
    try:
        with open("StudentDetails/studentdetails.csv") as f:
            reader = csv.reader(f)
            next(reader, None)  # Skip header row
            for row in reader:
                if len(row) >= 2:
                    try:
                        students[int(row[0])] = row[1]
                    except ValueError:
                        print(f"⚠️ Skipping invalid row: {row}")
    except FileNotFoundError:
        messagebox.showerror("Data Missing", "❌ studentdetails.csv not found.")
        return

    attendance_file = f"Attendance/Attendance_{datetime.now().strftime('%Y-%m-%d')}.csv"
    os.makedirs("Attendance", exist_ok=True)
    marked = set()

    # ✅ Define slot here
    hour_slot = get_current_slot()
    if hour_slot is None:
        cam.release()
        cv2.destroyAllWindows()
        messagebox.showinfo("Invalid Time", "Current time is not within any attendance slot.")
        return

    while True:
        ret, frame = cam.read()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.2, 5)

        for (x, y, w, h) in faces:
            id_, conf = recognizer.predict(gray[y:y+h, x:x+w])
            if conf < 60 and id_ not in marked:
                name = students.get(id_, "Unknown")
                time_now = datetime.now().strftime("%H:%M:%S")
                date_now = datetime.now().strftime("%Y-%m-%d")

                file_exists = os.path.isfile(attendance_file)
                with open(attendance_file, "a", newline='') as f:
                    writer = csv.writer(f)
                    if not file_exists:
                        writer.writerow(["ID", "Name", "Date", "Time", "Hour Slot"])
                    writer.writerow([id_, name, date_now, time_now, hour_slot])

                marked.add(id_)
                cv2.putText(frame, f"{name}", (x, y - 10), font, 1, (0, 255, 0), 2)

            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

        cv2.imshow("Attendance", frame)
        if cv2.waitKey(1) == ord('q'):
            break

    cam.release()
    cv2.destroyAllWindows()
    print("✅ Attendance Recorded")

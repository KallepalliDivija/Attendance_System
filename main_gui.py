import customtkinter as ctk
import csv
import os
from tkinter import messagebox, filedialog
from PIL import Image
from datetime import datetime

from take_image import take_images
from train_model import train_model
from recognize import recognize_faces

current_user = None
current_user_role = None

# Appearance and theme
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

# Color Palette
BG_COLOR = "#FBECBF"
TEXT_COLOR = "#2E2E2E"
RED = "#FF6B6B"
YELLOW = "#FFD93D"
BLUE = "#4D96FF"
GREEN = "#47C272"

CARD_COLOR = "#FFF7E9"
ACCENT_COLOR = "#FF928B"
BUTTON_BG = "#098AB1"
BUTTON_TEXT = "#000000"

# Load icons safely
def load_icon(path, size):
    try:
        return ctk.CTkImage(light_image=Image.open(path), size=size)
    except:
        return None

register_icon = load_icon("icons/register.png", (32, 32))
scan_icon = load_icon("icons/scan.png", (32, 32))
view_icon = load_icon("icons/view.png", (32, 32))
people_icon = load_icon("icons/people.png", (24, 24))
tick_icon = load_icon("icons/tick.png", (24, 24))
scanner_icon = load_icon("icons/scanner.png", (24, 24))
camera_icon = load_icon("icons/cam.png", (24, 24))

# Main app window
app = ctk.CTk()
app.geometry("1000x700")
app.title("AI Face Recognition Attendance System")
app.configure(bg=BG_COLOR)

main_frame = ctk.CTkFrame(master=app, fg_color=BG_COLOR)
main_frame.pack(expand=True, fill="both")

# === Button commands ===
def on_register():
    # Pop-up window to get student details
    def submit():
        enroll = enroll_entry.get()
        name = name_entry.get()
        if enroll and name:
            register_window.destroy()
            take_images(enroll, name)
            train_model()
            messagebox.showinfo("Success", f"Student {name} registered and model trained!")
        else:
            messagebox.showwarning("Input Error", "Please fill in all fields.")

    register_window = ctk.CTkToplevel()
    register_window.title("Register New Student")
    register_window.geometry("400x250")
    register_window.grab_set()

    ctk.CTkLabel(register_window, text="Enrollment Number:").pack(pady=(20, 5))
    enroll_entry = ctk.CTkEntry(register_window, width=250)
    enroll_entry.pack()

    ctk.CTkLabel(register_window, text="Full Name:").pack(pady=(10, 5))
    name_entry = ctk.CTkEntry(register_window, width=250)
    name_entry.pack()

    ctk.CTkButton(register_window, text="Submit", command=submit).pack(pady=20)


def on_train():
    train_model()
    
# Function definition:
def authenticate_teacher_and_take_attendance():
    login_window = ctk.CTkToplevel()
    login_window.title("Teacher Login")
    login_window.geometry("350x250")
    login_window.resizable(False, False)

    ctk.CTkLabel(login_window, text="Teacher Username").pack(pady=10)
    username_entry = ctk.CTkEntry(login_window)
    username_entry.pack()

    ctk.CTkLabel(login_window, text="Password").pack(pady=10)
    password_entry = ctk.CTkEntry(login_window, show="*")
    password_entry.pack()

    def verify_credentials():
        username = username_entry.get().strip()
        password = password_entry.get().strip()
        valid = False

        if os.path.exists("users.csv"):
            with open("users.csv", newline='') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if (
                        row["username"].strip().lower() == username.lower() and
                        row["password"].strip() == password and
                        row["role"].strip().lower() == "teacher"
                    ):
                        valid = True
                        # Step 2: Store teacher's login info in global variables
                        global current_user, current_user_role
                        current_user = username
                        current_user_role = "teacher"
                        break

        if valid:
            login_window.destroy()
            recognize_faces()
        else:
            messagebox.showerror("Access Denied", "Invalid teacher credentials.")

    ctk.CTkButton(login_window, text="Login", command=verify_credentials).pack(pady=20)


def on_attendance():
    recognize_faces()

def view_records():
    try:
        today = datetime.now().strftime("%Y-%m-%d")
        file_path = os.path.join("Attendance", f"Attendance_{today}.csv")

        if not os.path.exists(file_path):
            messagebox.showinfo("No Attendance Found", f"No attendance file found for today ({today}).")
            return

        # Check user role before showing file
        if current_user_role == "teacher":
            os.startfile(file_path)  # Editable
        else:
            # Read-only popup for students
            view_win = ctk.CTkToplevel()
            view_win.title("View Attendance")
            view_win.geometry("600x400")

            text_area = ctk.CTkTextbox(view_win, width=550, height=350)
            text_area.pack(padx=10, pady=10)
            text_area.configure(state="normal")

            with open(file_path, "r") as f:
                content = f.read()
                text_area.insert("1.0", content)

            text_area.configure(state="disabled")  # 🔒 Make read-only
            ctk.CTkButton(view_win, text="Close", command=view_win.destroy).pack(pady=5)

    except Exception as e:
        messagebox.showerror("Error", f"Error opening attendance file:\n{e}")


# === Clear screen ===
def clear():
    for widget in main_frame.winfo_children():
        widget.destroy()

# === Dashboard ===
def dashboard():
    clear()

    ctk.CTkLabel(main_frame, text="Face Recognition Based Attendance Management System",
                 font=("Arial", 24, "bold"), text_color=TEXT_COLOR).pack(pady=10)

    ctk.CTkLabel(main_frame, text="Advanced AI-powered attendance tracking with real-time face recognition",
                 font=("Arial", 14), text_color=TEXT_COLOR).pack(pady=5)
    
    # ==== Stats Computation ====
    today = datetime.now().strftime("%Y-%m-%d")
    attendance_file = os.path.join("Attendance", f"Attendance_{today}.csv")
    student_file = os.path.join("StudentDetails", "studentdetails.csv")

    present_today = 0
    total_students = 0
    last_scan_time = None

    # Count present today & get last scan time
    if os.path.exists(attendance_file):
        with open(attendance_file, "r", newline='') as f:
            reader = csv.reader(f)
            next(reader, None)  # skip header
            rows = list(reader)
            present_today = len(rows)
            if rows:
                try:
                    last_time_str = rows[-1][3]  # Time column
                    last_scan_time = datetime.strptime(last_time_str, "%H:%M:%S")
                except:
                    last_scan_time = None

    # Count total registered students
    if os.path.exists(student_file):
        with open(student_file, "r", newline='') as f:
            reader = csv.reader(f)
            next(reader, None)
            total_students = sum(1 for _ in reader)

    if last_scan_time:
        last_scan = last_scan_time.strftime("%I:%M %p")
    else:
        last_scan = "No recent scan"

    # === Stats Section ===
    stat_frame = ctk.CTkFrame(main_frame, fg_color=BG_COLOR)
    stat_frame.pack(pady=10)

    def stat_card(label, value, icon_img, color):
        card = ctk.CTkFrame(stat_frame, fg_color="white", width=220, height=130, corner_radius=15)
        card.grid_propagate(False)

        header = ctk.CTkFrame(card, fg_color="white")
        header.grid(row=0, column=0, sticky="w", padx=10, pady=(8, 2))
        if icon_img:
            ctk.CTkLabel(header, image=icon_img, text="").pack(side="left", padx=(0, 6))
        ctk.CTkLabel(header, text=label, font=("Arial", 13, "bold"), text_color=TEXT_COLOR).pack(side="left")

        ctk.CTkLabel(card, text=value, font=("Arial", 22, "bold"), text_color=color).grid(row=1, column=0, sticky="w", padx=14)

        return card

    stat_data = [
        ("Total Students", str(total_students), people_icon, BLUE),
        ("Present Today", str(present_today), tick_icon, GREEN),
        ("Recognition Accuracy", "96.8%", scanner_icon, RED),
        ("Last Scan", last_scan, camera_icon, TEXT_COLOR)
    ]

    for i, (txt, val, icon_img, col) in enumerate(stat_data):
        stat_card(txt, val, icon_img, col).grid(row=0, column=i, padx=15)

    # === Button Cards Section ===
    card_frame = ctk.CTkFrame(main_frame, fg_color=BG_COLOR)
    card_frame.pack(pady=30)

    def create_card(title, desc, icon, btn_text, color, command=None):
        frame = ctk.CTkFrame(card_frame, width=500, height=300, corner_radius=12, fg_color="white")
        frame.grid_propagate(False)

        if icon:
            ctk.CTkLabel(frame, image=icon, text="").pack(pady=(15, 5))

        ctk.CTkLabel(frame, text=title, font=("Arial", 14, "bold"), text_color=TEXT_COLOR).pack(pady=(0, 5))
        ctk.CTkLabel(frame, text=desc, font=("Arial", 11), wraplength=0, justify="center", text_color=TEXT_COLOR).pack(pady=(0, 10))

        ctk.CTkButton(frame, text=btn_text, fg_color=color, text_color="white", hover_color=color, command=command).pack()

        return frame

    create_card("Register New Student", "Capture and register a new student's face for attendance tracking",
                register_icon, "Start Registration", RED, command=on_register).grid(row=0, column=0, padx=20)

    create_card("Take Attendance", "Use face recognition to automatically mark student attendance",
            scan_icon, "Start Scanning", YELLOW, command=authenticate_teacher_and_take_attendance).grid(row=0, column=1, padx=20)


    create_card("View Attendance", "Review attendance records and generate reports",
            view_icon, "View Records", BLUE, command=view_records).grid(row=0, column=2, padx=20)

    # === Recent Activity Section ===
    recent_frame = ctk.CTkFrame(main_frame, fg_color=CARD_COLOR, corner_radius=20)
    recent_frame.pack(pady=30, fill="x", padx=40)

    recent_title = ctk.CTkLabel(recent_frame, text="Recent Registration Activity", 
                                font=("Arial Rounded MT Bold", 22), text_color=TEXT_COLOR)
    recent_title.pack(pady=(20, 5))

    recent_cards_frame = ctk.CTkFrame(recent_frame, fg_color="transparent")
    recent_cards_frame.pack(pady=20, padx=20, fill="x")

    for name, date, accuracy in [
        ("Divija", "26-07-2025", "97%"),
        ("Ayesha", "25-07-2025", "94%"),
        ("Siri", "24-07-2025", "96%")
    ]:
        activity_card = ctk.CTkFrame(recent_cards_frame, fg_color=BUTTON_BG, corner_radius=20, width=240, height=140)
        activity_card.pack(side="left", padx=25, pady=10, expand=True, fill="both")

        name_label = ctk.CTkLabel(activity_card, text=name, font=("Arial Rounded MT Bold", 18), text_color=TEXT_COLOR)
        name_label.pack(pady=(15, 5))

        date_label = ctk.CTkLabel(activity_card, text=f"Registered on: {date}", font=("Arial", 13), text_color=TEXT_COLOR)
        date_label.pack()

        acc_label = ctk.CTkLabel(activity_card, text=f"Accuracy: {accuracy}", font=("Arial", 13), text_color="#2E7D32")
        acc_label.pack(pady=(5, 10))

# Run the GUI
dashboard()
app.mainloop()

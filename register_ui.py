import customtkinter as ctk
from tkinter import messagebox
from take_image import take_images
from train_model import train_model
import os
import csv

# Set customtkinter appearance
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

# Main app window
app = ctk.CTk()
app.geometry("600x400")
app.title("Register New Student")

# Main frame
frame = ctk.CTkFrame(app, fg_color="#FFF5E1")
frame.pack(expand=True, fill="both", padx=20, pady=20)

# UI elements
ctk.CTkLabel(frame, text="Register New Student", font=("Poppins", 20, "bold"), text_color="#2E2E2E").pack(pady=10)
ctk.CTkLabel(frame, text="Capture student's face for registration", font=("Poppins", 12)).pack(pady=5)

# Entry fields
enroll_entry = ctk.CTkEntry(frame, placeholder_text="Enrollment Number", width=300)
enroll_entry.pack(pady=10)

name_entry = ctk.CTkEntry(frame, placeholder_text="Full Name", width=300)
name_entry.pack(pady=10)

# Registration function
def register_face():
    enroll = enroll_entry.get()
    name = name_entry.get()

    if not enroll or not name:
        messagebox.showwarning("Input Required", "Please enter both enrollment number and name.")
        return

    

    # Call functions to capture image and train model
    take_images(enroll, name)
    train_model()

    # Create empty attendance file if not exists
    attendance_dir = "Attendance"
    if not os.path.exists(attendance_dir):
        os.makedirs(attendance_dir)
    filename = os.path.join(attendance_dir, f"attendance_{enroll}.csv")
    if not os.path.exists(filename):
        with open(filename, "w", newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Time", "Status"])

    messagebox.showinfo("Success", f"Face registered and model updated for {name}.")

# Register button
ctk.CTkButton(frame, text="Start Camera & Register", command=register_face, fg_color="#E57373").pack(pady=20)

# Run the app
app.mainloop()

import customtkinter as ctk
from tkinter import filedialog
import threading
import gesture_controller

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

video_path = None


def choose_video():
    global video_path
    video_path = filedialog.askopenfilename(
        filetypes=[("Videos", "*.mp4 *.mkv *.avi")]
    )

    video_label.configure(text=video_path.split("/")[-1])


def update_ui(type_, value):

    if type_ == "Gesture":
        gesture_label.configure(text=f"Gesture: {value}")

    if type_ == "Volume":
        volume_label.configure(text=f"Volume: {value}%")


def start():

    if video_path is None:
        gesture_label.configure(text="Select video first")
        return

    thread = threading.Thread(
        target=gesture_controller.run_gesture_control,
        args=(video_path, update_ui)
    )

    thread.start()


def stop():
    gesture_controller.stop()


app = ctk.CTk()
app.geometry("500x420")
app.title("Gesture Media Player")

title = ctk.CTkLabel(app, text="Gesture Video Player", font=("Arial", 26))
title.pack(pady=20)


select_btn = ctk.CTkButton(app, text="Select Video", command=choose_video)
select_btn.pack(pady=10)


video_label = ctk.CTkLabel(app, text="No video selected")
video_label.pack()


start_btn = ctk.CTkButton(app, text="Play", command=start)
start_btn.pack(pady=15)


stop_btn = ctk.CTkButton(app, text="Stop", fg_color="red", command=stop)
stop_btn.pack()


gesture_label = ctk.CTkLabel(app, text="Gesture: None", font=("Arial", 18))
gesture_label.pack(pady=20)


volume_label = ctk.CTkLabel(app, text="Volume: --", font=("Arial", 18))
volume_label.pack()


app.mainloop()
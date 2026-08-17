import cv2
import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import threading
import time

from pose_detector import PoseDetector
from counter import get_exercise_counter
from utils import draw_progress_bar
from drawing_utils import draw_stylized_skeleton


class PoseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pose Detection – Exercise Counter")
        self.root.geometry("960x860")
        self.root.configure(bg="white")

        # State
        self.running = False
        self.cap = None
        self.frame = None
        self.detector = PoseDetector()
        self.counter = get_exercise_counter("Squat")

        # Layout
        self.panel = tk.Label(root, bg="black")
        self.panel.pack(padx=10, pady=10)

        # Control frame (top buttons)
        ctrl_frame = tk.Frame(root, bg="white")
        ctrl_frame.pack(pady=5)

        self.exercise_var = tk.StringVar(value="Squat")
        exercises = ["Squat", "Push-Up", "Shoulder Press", "Jumping Jack"]
        tk.OptionMenu(ctrl_frame, self.exercise_var, *exercises, command=self.change_exercise).pack(side=tk.LEFT, padx=10)

        self.enable_progress = tk.BooleanVar(value=True)
        self.enable_stylized = tk.BooleanVar(value=False)

        tk.Checkbutton(ctrl_frame, text="Show Progress Bar", variable=self.enable_progress, bg="white").pack(side=tk.LEFT, padx=5)
        tk.Checkbutton(ctrl_frame, text="Stylized Skeleton View", variable=self.enable_stylized, bg="white").pack(side=tk.LEFT, padx=5)

        # Info & Feedback
        self.info = tk.Label(root, text="Ready", font=("Helvetica", 14), bg="white")
        self.info.pack(pady=5)
        self.feedback_label = tk.Label(root, text="", font=("Helvetica", 12), fg="blue", bg="white")
        self.feedback_label.pack(pady=5)

        # Button frame
        btn_frame = tk.Frame(root, bg="white")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="▶ Start Live", command=self.start_camera, width=20).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="📷 Upload Image", command=self.upload_image, width=20).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🎞 Upload Video", command=self.upload_video, width=20).pack(side=tk.LEFT, padx=5)
        self.stop_btn = tk.Button(btn_frame, text="⛔ Stop", command=self.stop_camera, width=20)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        self.back_to_live_btn = tk.Button(root, text="↩ Back to Live Mode", command=self.start_camera, width=25)
        self.back_to_live_btn.pack(pady=5)
        self.back_to_live_btn.pack_forget()  # Hidden initially

    def change_exercise(self, selection):
        self.counter = get_exercise_counter(selection)
        self.info.config(text=f"Exercise: {selection}")
        self.feedback_label.config(text="")

    def start_camera(self):
        self.stop_camera()
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.info.config(text="Error: Webcam not found")
            return
        self.running = True
        self.info.config(text="Camera started")
        self.back_to_live_btn.pack_forget()
        threading.Thread(target=self.update_loop, daemon=True).start()

    def stop_camera(self):
        self.running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        self.panel.config(image='')
        self.feedback_label.config(text="")
        self.info.config(text="Camera stopped.")

    def update_loop(self):
        while self.running and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                break
            self.process_frame(frame)
        self.stop_camera()

    def upload_image(self):
        self.stop_camera()
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg *.png *.jpeg")])
        if path:
            img = cv2.imread(path)
            if img is not None:
                self.process_frame(img, single_frame=True)

    def upload_video(self):
        self.stop_camera()
        path = filedialog.askopenfilename(filetypes=[("Video Files", "*.mp4 *.avi *.mov")])
        if path:
            cap = cv2.VideoCapture(path)
            if not cap.isOpened():
                self.info.config(text="Error: Couldn't open video")
                return
            self.info.config(text="Playing video...")
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                self.process_frame(frame)
                self.root.update_idletasks()
                self.root.update()
                time.sleep(0.025)
            cap.release()
            self.info.config(text="Video playback done.")
            self.back_to_live_btn.pack()

    def process_frame(self, frame, single_frame=False):
        frame, results = self.detector.detect(frame)
        landmarks = self.detector.get_landmarks(results, frame.shape)
        count, angle_or_val, feedback = self.counter.update(landmarks)

        if self.enable_progress.get() and angle_or_val is not None:
            draw_progress_bar(frame, angle_or_val)

        if self.enable_stylized.get() and landmarks:
            frame = draw_stylized_skeleton(landmarks, frame.shape)

        if angle_or_val is not None:
            cv2.putText(frame, f"Angle: {angle_or_val}", (40, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 100, 0), 2)
        cv2.putText(frame, f"Reps: {count}", (40, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 200, 0), 3)

        self.frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(self.frame).resize((860, 640))
        imgtk = ImageTk.PhotoImage(image=img)

        self.panel.imgtk = imgtk
        self.panel.config(image=imgtk)
        self.feedback_label.config(text=f"Feedback: {feedback}")

        if single_frame:
            self.info.config(text="Image processed. Use another or return to camera.")
            self.back_to_live_btn.pack()


if __name__ == "__main__":
    root = tk.Tk()
    app = PoseApp(root)
    root.mainloop()

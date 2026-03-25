import tkinter as tk
from tkinter import messagebox as ms
from PIL import Image, ImageTk
import subprocess
import threading
import os

# ---------------- MAIN WINDOW ----------------
root = tk.Tk()
root.title("Object Detection and Display Count Using Machine Learning")

# Fullscreen window
w, h = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry(f"{w}x{h}+0+0")

# ---------------- BACKGROUND IMAGE ----------------
try:
    image2 = Image.open("face.jpg")
    image2 = image2.resize((w, h), Image.Resampling.LANCZOS)
    background_image = ImageTk.PhotoImage(image2)

    background_label = tk.Label(root, image=background_image)
    background_label.place(x=0, y=0, relwidth=1, relheight=1)
except Exception as e:
    ms.showwarning("Warning", f"Background image not found.\n{e}")
    root.configure(bg="#152238")

# ---------------- TITLE LABEL ----------------
label_l1 = tk.Label(
    root,
    text="Object Detection and Display Count Using Machine Learning",
    font=("Times New Roman", 30, "bold"),
    background="#152238",
    fg="white",
    width=70,
    height=2
)
label_l1.place(x=0, y=0)

# ---------------- FUNCTION DEFINITIONS ----------------
def run_script(script_name):
    """Run another Python file in a new visible window (non-blocking)."""
    if os.path.exists(script_name):
        try:
            # Run in new process window (visible)
            subprocess.Popen(["python", script_name])
        except Exception as e:
            ms.showerror("Error", f"Error running {script_name}:\n{e}")
    else:
        ms.showerror("Error", f"File '{script_name}' not found!")

def log():
    """Run specific object detection (cam.py)."""
    run_script("cam.py")

def obj():
    """Run generic object detection (object_animals.py)."""
    run_script("object_animals.py")

def window():
    """Close the application."""
    root.destroy()

# ---------------- BUTTONS ----------------
button1 = tk.Button(
    root,
    text="Specific Object Detection",
    command=log,
    width=25,
    height=2,
    font=('Times New Roman', 20, 'bold'),
    bg="skyblue",
    fg="black"
)
button1.place(x=500, y=300)

button2 = tk.Button(
    root,
    text="Generic Object Detection",
    command=obj,
    width=25,
    height=2,
    font=('Times New Roman', 20, 'bold'),
    bg="yellow",
    fg="black"
)
button2.place(x=500, y=420)

button3 = tk.Button(
    root,
    text="Exit",
    command=window,
    width=25,
    height=2,
    font=('Times New Roman', 20, 'bold'),
    bg="black",
    fg="white"
)
button3.place(x=500, y=540)

# ---------------- MAINLOOP ----------------
root.mainloop()

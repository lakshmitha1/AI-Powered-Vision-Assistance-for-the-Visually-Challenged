import tkinter as tk
from tkinter import messagebox as ms
import sqlite3, os, sys
from subprocess import call
from PIL import Image, ImageTk
import pyttsx3
import speech_recognition as sr
import time
import threading

# ---------- SPEECH ENGINE ----------
engine = pyttsx3.init()
engine.setProperty('rate', 170)
engine.setProperty('volume', 1.0)

def speak(text):
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print("Speech error:", e)

def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 Listening...")
        r.adjust_for_ambient_noise(source, duration=0.8)
        audio = r.listen(source)
    try:
        text = r.recognize_google(audio)
        print("🗣 You said:", text)
        return text.lower().strip()
    except sr.UnknownValueError:
        speak("Sorry, I did not understand. Please repeat.")
        return ""
    except Exception as e:
        print("Speech error:", e)
        return ""

# ---------- DATABASE PATH ----------
HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(HERE, "evaluation.db")

with sqlite3.connect(DB_PATH) as conn:
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Fullname TEXT,
            address TEXT,
            username TEXT UNIQUE,
            Email TEXT,
            Phoneno TEXT,
            Gender TEXT,
            age TEXT,
            password TEXT
        )
    """)
    conn.commit()

# ---------- WINDOW ----------
root = tk.Tk()
root.title("Voice Assisted Login")
root.state('zoomed')  # Fullscreen

# ---------- BACKGROUND IMAGE ----------
def set_background(image_path):
    try:
        bg_img = Image.open(image_path)
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        bg_img = bg_img.resize((screen_width, screen_height), Image.Resampling.LANCZOS)
        bg_photo = ImageTk.PhotoImage(bg_img)
        bg_label = tk.Label(root, image=bg_photo)
        bg_label.image = bg_photo
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        return bg_label
    except Exception as e:
        print("Background image error:", e)
        root.configure(bg="#192841")
        return None

bg_label = set_background('1.jpg')

username_var = tk.StringVar()
password_var = tk.StringVar()

# ---------- OPEN PROGRAM ----------
def open_program(choice):
    PY = sys.executable
    if "generic" in choice:
        speak("Opening Generic Detection for animals.")
        target = os.path.join(HERE, "object_animals.py")
    elif "object" in choice:
        speak("Opening Specific Object Detection.")
        target = os.path.join(HERE, "object.py")
    else:
        speak("Opening Object Detection by default.")
        target = os.path.join(HERE, "object.py")

    if os.path.exists(target):
        root.destroy()
        call([PY, target])
    else:
        ms.showerror("Error", f"{target} not found.")

# ---------- LOGOUT ----------
def logout():
    speak("Logging out. Goodbye.")
    ms.showinfo("Logout", "You have been logged out successfully.")
    root.destroy()

# ---------- ASK VOICE AFTER LOGIN ----------
def ask_detection_choice():
    time.sleep(1)
    speak("Do you want Specific Object Detection, Generic Object Detection, or Logout?")
    choice = listen()

    if "generic" in choice:
        open_program("generic")
    elif "object" in choice or "specific" in choice:
        open_program("object")
    elif "logout" in choice:
        logout()
    else:
        speak("Sorry, I did not understand your choice. Please select manually.")

# ---------- AFTER LOGIN PAGE ----------
def show_detection_buttons():
    for widget in root.winfo_children():
        widget.destroy()

    set_background("face.jpg")

    def styled_button(text, color, hover_color, command):
        btn = tk.Button(root, text=text, command=command,
                        bg=color, fg="white",
                        font=("Times New Roman", 18, "bold"),
                        activebackground=hover_color,
                        activeforeground="white",
                        relief="flat",
                        bd=0,
                        width=22, height=2)
        btn.configure(highlightthickness=2, highlightbackground="white")
        btn.pack(pady=20)
        return btn

    tk.Label(root, text="Choose Detection Type", font=("Times New Roman", 30, "bold"),
             fg="white", bg="#000000", relief="flat").pack(pady=50)

    styled_button("Specific Object Detection", "#006400", "#228B22",
                  lambda: open_program("object"))
    styled_button("Generic Object Detection", "#FF8C00", "#FFA500",
                  lambda: open_program("generic"))
    styled_button("Logout", "#B22222", "#FF0000", logout)

    # Start voice question after 2.5s
    root.after(2500, ask_detection_choice)

# ---------- LOGIN ----------
def login():
    un = username_var.get().strip().lower().replace(" ", "")
    pw = password_var.get().strip().lower().replace(" ", "")
    
    if not un or not pw:
        ms.showwarning("Warning", "Enter username and password")
        return

    try:
        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            c.execute("SELECT * FROM users")
            users = c.fetchall()

            valid = False
            fullname = ""
            for user in users:
                db_un = (user[3] or "").strip().lower().replace(" ", "")
                db_pw = (user[8] or "").strip().lower().replace(" ", "")
                if db_un == un and db_pw == pw:
                    valid = True
                    fullname = user[1] or un
                    break

        if valid:
            ms.showinfo("Login Successful", f"Welcome, {fullname}!")
            speak(f"Welcome {fullname}")
            show_detection_buttons()
        else:
            speak("Invalid username or password. Please try again.")
            ms.showerror("Error", "Invalid username or password")

    except Exception as e:
        print("DB error:", e)
        ms.showerror("Database Error", str(e))

# ---------- REGISTER REDIRECT ----------
def register():
    root.destroy()
    PY = sys.executable
    regpath = os.path.join(HERE, "voice_registration.py")
    if os.path.exists(regpath):
        call([PY, regpath])
    else:
        speak("Registration file not found.")

# ---------- VOICE LOGIN ----------
def voice_login():
    speak("Welcome to voice assisted login.")
    speak("Please say your username.")
    uname = listen()
    username_var.set(uname)

    speak("Please say your password.")
    pwd = listen()
    password_var.set(pwd)

    login()

# ---------- UI ----------
frame = tk.Frame(root, bg="white")
frame.place(relx=0.5, rely=0.5, anchor="center", width=400, height=350)

tk.Label(frame, text="VOICE LOGIN", font=("Times New Roman", 24, "bold"), bg="white").pack(pady=10)
tk.Label(frame, text="Username:", bg="white").pack(pady=5)
tk.Entry(frame, textvariable=username_var).pack(pady=5)
tk.Label(frame, text="Password:", bg="white").pack(pady=5)
tk.Entry(frame, textvariable=password_var, show="*").pack(pady=5)

tk.Button(frame, text="Login", command=login, bg="green", fg="white", width=12).pack(pady=10)
tk.Button(frame, text="Voice Login", command=voice_login, bg="orange", fg="white", width=12).pack(pady=10)
tk.Button(frame, text="Register", command=register, bg="blue", fg="white", width=12).pack(pady=10)

root.mainloop()

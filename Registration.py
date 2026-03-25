import tkinter as tk
from tkinter import messagebox as ms
import sqlite3, os, time
from PIL import Image, ImageTk
import pyttsx3
import speech_recognition as sr

# ==================== SPEECH ENGINE ====================
engine = pyttsx3.init('sapi5')
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)

def speak(text):
    engine.stop()
    engine.say(text)
    engine.runAndWait()

# ==================== SPEECH RECOGNIZER ====================
recognizer = sr.Recognizer()
recognizer.dynamic_energy_threshold = True
recognizer.energy_threshold = 300

mic = sr.Microphone()

# Calibrate mic ONCE
with mic as source:
    recognizer.adjust_for_ambient_noise(source, duration=2)

def listen():
    """Stable voice input function"""
    try:
        with mic as source:
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=10)
        text = recognizer.recognize_google(audio, language="en-IN")
        print("User said:", text)
        return text
    except sr.WaitTimeoutError:
        speak("No speech detected. Please try again.")
        return ""
    except sr.UnknownValueError:
        speak("Sorry, I could not understand. Speak slowly.")
        return ""
    except sr.RequestError:
        speak("Speech service error.")
        return ""

# ==================== DATABASE ====================
DB_PATH = os.path.join(os.getcwd(), "evaluation.db")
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

# ==================== GUI ====================
root = tk.Tk()
root.title("Voice-Assisted Registration")
root.state("zoomed")

# ==================== BACKGROUND ====================
def update_background(event=None):
    global bg_img
    w, h = root.winfo_width(), root.winfo_height()
    img = Image.open("2.jpg").resize((w, h), Image.Resampling.LANCZOS)
    bg_img = ImageTk.PhotoImage(img)
    bg_label.config(image=bg_img)

bg_label = tk.Label(root)
bg_label.place(x=0, y=0, relwidth=1, relheight=1)
root.bind("<Configure>", update_background)

# ==================== MAIN FRAME ====================
frame = tk.Frame(root, bg="#1e2a78", bd=5, relief="ridge",
                 highlightbackground="white", highlightthickness=2)
frame.place(relx=0.5, rely=0.5, anchor="center", width=550, height=470)

tk.Label(frame, text="Voice-Assisted Registration",
         font=("Times New Roman", 22, "bold"),
         bg="#10194e", fg="white").pack(fill="x", pady=5)

# ==================== INPUT FIELDS ====================
fields = ["Full Name:", "Address:", "Username:", "Email:", "Phone:", "Age:", "Password:", "Confirm Password:"]
entries = {}

for i, field in enumerate(fields):
    tk.Label(frame, text=field, bg="#1e2a78", fg="white",
             font=("Arial", 11, "bold")).place(x=60, y=60 + i * 35)
    ent = tk.Entry(frame, width=30, show="*" if "Password" in field else "")
    ent.place(x=220, y=60 + i * 35)
    entries[field] = ent

# ==================== GENDER ====================
gender_var = tk.StringVar()
tk.Label(frame, text="Gender:", bg="#1e2a78", fg="white",
         font=("Arial", 11, "bold")).place(x=60, y=340)
tk.Radiobutton(frame, text="Male", variable=gender_var,
               value="Male", bg="#1e2a78", fg="white").place(x=220, y=340)
tk.Radiobutton(frame, text="Female", variable=gender_var,
               value="Female", bg="#1e2a78", fg="white").place(x=300, y=340)

# ==================== VOICE REGISTRATION ====================
def voice_registration():
    speak("Welcome to voice assisted registration.")

    # Collect all fields via voice
    for label, entry in entries.items():
        speak(f"Please say your {label.replace(':','')}")
        time.sleep(0.5)
        value = listen()
        if value:
            entry.delete(0, tk.END)
            entry.insert(0, value)

    # Gender input
    speak("Please say your gender.")
    g = listen().lower()
    if "female" in g:
        gender_var.set("Female")
    else:
        gender_var.set("Male")

    # AUTO REGISTER without confirmation
    speak("All details captured successfully. Registering now.")
    register_user()

# ==================== REGISTER FUNCTION ====================
def register_user():
    data = {k: v.get().strip() for k, v in entries.items()}
    gender = gender_var.get()

    if not all(data.values()) or not gender:
        speak("Please fill all fields.")
        ms.showwarning("Warning", "All fields required")
        return

    if data["Password:"] != data["Confirm Password:"]:
        speak("Passwords do not match.")
        ms.showerror("Error", "Passwords do not match")
        return

    try:
        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            c.execute("""
                INSERT INTO users
                (Fullname, address, username, Email, Phoneno, Gender, age, password)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data["Full Name:"], data["Address:"], data["Username:"],
                data["Email:"], data["Phone:"], gender, data["Age:"],
                data["Password:"]
            ))
            conn.commit()

        speak("Registration successful.")
        ms.showinfo("Success", "Registration Successful")
        root.destroy()
        os.system("python Login.py")

    except sqlite3.IntegrityError:
        speak("Username already exists.")
        ms.showerror("Error", "Username already exists")

# ==================== BUTTONS ====================
tk.Button(frame, text="Voice Registration", bg="#004aad", fg="white",
          font=("Arial", 11, "bold"), width=18, command=voice_registration).place(x=190, y=380)

tk.Button(frame, text="Register", bg="green", fg="white",
          font=("Arial", 11, "bold"), width=12, command=register_user).place(x=150, y=420)

tk.Button(frame, text="Cancel", bg="red", fg="white",
          font=("Arial", 11, "bold"), width=12, command=root.destroy).place(x=310, y=420)

# ==================== START ====================
update_background()
root.mainloop()

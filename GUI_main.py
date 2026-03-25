import tkinter as tk
from tkinter import messagebox as ms
from PIL import Image, ImageTk
from subprocess import call
import sys
import os
import speech_recognition as sr
import pyttsx3
import time

# ---------- MAIN WINDOW ----------
root = tk.Tk()
root.configure(background="brown")
w, h = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry("%dx%d+0+0" % (w, h))
root.title("Object Detection Using Machine Learning")

# ---------- BACKGROUND IMAGE ----------
try:
    image2 = Image.open('oc3.jpg')
    image2 = image2.resize((w, h), Image.LANCZOS)
    background_image = ImageTk.PhotoImage(image2)
    background_label = tk.Label(root, image=background_image)
    background_label.place(x=0, y=0, relwidth=1, relheight=1)
except Exception as e:
    print("Background not loaded:", e)
    background_label = tk.Label(root, bg="brown")
    background_label.place(x=0, y=0, relwidth=1, relheight=1)

# ---------- TITLE ----------
label_l1 = tk.Label(
    root,
    text="..Object Detection Using Machine Learning..",
    font=("Times New Roman", 35, 'bold'),
    background="#152238",
    fg="white",
    width=55,
    height=1
)
label_l1.place(x=0, y=0)

PY = sys.executable
HERE = os.getcwd()

# ---------- BUTTON FUNCTIONS ----------
def open_login():
    root.destroy()
    call([PY, os.path.join(HERE, "Login.py")])

def open_register():
    root.destroy()
    call([PY, os.path.join(HERE, "Registration.py")])

def exit_app():
    if ms.askyesno("Exit", "Are you sure you want to exit?"):
        root.destroy()

# ---------- BUTTONS ----------
xpos = int(w * 0.6)
button1 = tk.Button(root, text="Login", command=open_login,
                    width=18, height=2, font=('times', 18, 'bold'),
                    bg="blue", fg="white")
button1.place(x=xpos, y=250)

button2 = tk.Button(root, text="Register", command=open_register,
                    width=18, height=2, font=('times', 18, 'bold'),
                    bg="green", fg="white")
button2.place(x=xpos, y=350)

button4 = tk.Button(root, text="Exit", command=exit_app,
                    width=18, height=2, font=('times', 18, 'bold'),
                    bg="red", fg="white")
button4.place(x=xpos, y=450)

# ---------- SPEAK FUNCTION ----------
def speak(text):
    engine = pyttsx3.init()
    engine.setProperty('rate', 170)
    engine.say(text)
    engine.runAndWait()

# ---------- VOICE INPUT ----------
def ask_user_choice():
    speak("Please say which option you want. Login or Register.")
    time.sleep(1)
    speak("Please talk now.")
    
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 Listening for user choice...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        audio = recognizer.listen(source, timeout=6, phrase_time_limit=5)

    try:
        choice = recognizer.recognize_google(audio).lower()
        print("You said:", choice)

        if "login" in choice:
            speak("Opening login window.")
            open_login()
        elif "register" in choice:
            speak("Opening registration window.")
            open_register()
        else:
            speak("Sorry, I did not understand. Please try again.")
            ms.showwarning("Try Again", "Could not understand your voice. Please click manually.")
    except Exception as e:
        speak("Sorry, I could not hear you clearly. Please click manually.")
        print("Voice error:", e)

# ---------- START VOICE PROMPT AUTOMATICALLY ----------
root.after(2500, ask_user_choice)

# ---------- MAIN LOOP ----------
root.mainloop()

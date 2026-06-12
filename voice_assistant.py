import speech_recognition as sr
import pyttsx3
import tkinter as tk
from tkinter import scrolledtext, filedialog
import webbrowser
import datetime
import threading
import os
import random

# ================= GLOBAL =================
assistant_running = False
wave_running = False
is_dark_mode = True
bars = []

# ================= SPEECH =================
engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)
engine.setProperty('rate', 170)

def speak(text):
    engine.stop()
    engine.say(text)
    engine.runAndWait()

# ================= AI =================
def ask_ai(text):
    if "time" in text:
        return datetime.datetime.now().strftime("The time is %I:%M %p")
    elif "date" in text:
        return datetime.datetime.now().strftime("Today is %d %B %Y")
    elif "hello" in text:
        return "Hello, how can I help you?"
    elif "your name" in text:
        return "My name is RAVO, your assistant."
    elif "virat kohli" in text:
        return "Virat Kohli is one of the greatest cricketers in the world."
    elif "india" in text:
        return "India is a country in South Asia."
    else:
        webbrowser.open(f"https://www.google.com/search?q={text}")
        return "I searched this on Google."

# ================= OUTPUT =================
def update_output(text):
    output.insert(tk.END, text + "\n")
    output.see(tk.END)

# ================= WAVE =================
def create_wave():
    global bars
    canvas.delete("all")
    bars = []
    x = 20
    for i in range(30):
        bar = canvas.create_rectangle(x, 100, x+6, 100, fill="#00f5ff")
        bars.append(bar)
        x += 10

def animate_wave():
    if not wave_running:
        return
    for bar in bars:
        h = random.randint(20, 100)
        canvas.coords(bar,
                      canvas.coords(bar)[0],
                      120-h,
                      canvas.coords(bar)[2],
                      120)
    root.after(50, animate_wave)

def start_wave():
    global wave_running
    wave_running = True
    create_wave()
    animate_wave()

def stop_wave():
    global wave_running
    wave_running = False
    canvas.delete("all")

# ================= LISTEN =================
def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        status.config(text="🎤 Listening...", fg="#00ffcc")
        start_wave()
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source)

    stop_wave()

    try:
        status.config(text="🤖 Thinking...", fg="yellow")
        cmd = r.recognize_google(audio)
        update_output("You: " + cmd)
        return cmd.lower()
    except:
        return ""

# ================= COMMAND =================
def handle_command(cmd):

    # ===== WEBSITES =====
    websites = {
        "youtube": "https://youtube.com",
        "google": "https://google.com",
        "whatsapp": "https://web.whatsapp.com",
        "instagram": "https://instagram.com",
        "facebook": "https://facebook.com",
        "linkedin": "https://linkedin.com",
        "snapchat": "https://snapchat.com",
        "telegram": "https://web.telegram.org"
    }

    for key in websites:
        if key in cmd:
            speak(f"Opening {key}")
            webbrowser.open(websites[key])
            return

    # ===== APPS =====
    apps = {
        "chrome": "start chrome",
        "browser": "start chrome",
        "notepad": "start notepad",
        "calculator": "start calc",
        "paint": "start mspaint",
        "word": "start winword",
        "excel": "start excel",
        "powerpoint": "start powerpnt",
        "file explorer": "start explorer"
    }

    for key in apps:
        if key in cmd:
            speak(f"Opening {key}")
            os.system(apps[key])
            return

    # ===== SEARCH =====
    if "search" in cmd:
        speak("What should I search?")
        query = listen()
        webbrowser.open(f"https://google.com/search?q={query}")
        return

    # ===== EXIT =====
    if "exit" in cmd or "stop" in cmd:
        stop_assistant()
        return

    # ===== AI =====
    update_output("AI Thinking...")
    ans = ask_ai(cmd)
    update_output("AI: " + ans)
    speak(ans)

# ================= LOOP =================
def run():
    global assistant_running
    speak("Assistant started")

    while assistant_running:
        cmd = listen()
        if cmd:
            handle_command(cmd)

    status.config(text="Idle", fg="white")

# ================= BUTTONS =================
def start_assistant():
    global assistant_running
    if not assistant_running:
        assistant_running = True
        threading.Thread(target=run, daemon=True).start()

def stop_assistant():
    global assistant_running
    assistant_running = False
    speak("Assistant stopped")

def clear_history():
    output.delete(1.0, tk.END)

def save_history():
    file = filedialog.asksaveasfilename(defaultextension=".txt")
    if file:
        with open(file, "w") as f:
            f.write(output.get(1.0, tk.END))
        speak("History saved")

# ================= DARK / LIGHT =================
def toggle_mode():
    global is_dark_mode

    is_dark_mode = not is_dark_mode

    if is_dark_mode:
        root.config(bg="#0a0f1c")
        output.config(bg="#111827", fg="#00ffcc")
    else:
        root.config(bg="white")
        output.config(bg="white", fg="black")

# ================= UI =================
root = tk.Tk()
root.title("RAVO AI Assistant 🔥")
root.geometry("750x720")
root.config(bg="#0a0f1c")

title = tk.Label(root, text="RAVO AI",
                 font=("Arial", 20, "bold"),
                 bg="#0a0f1c", fg="#00f5ff")
title.pack(pady=10)

status = tk.Label(root, text="Idle",
                  font=("Arial", 12),
                  bg="#0a0f1c", fg="white")
status.pack()

canvas = tk.Canvas(root, width=500, height=120,
                   bg="#0a0f1c", highlightthickness=0)
canvas.pack(pady=10)

btn_frame = tk.Frame(root, bg="#0a0f1c")
btn_frame.pack(pady=10)

def btn(text, cmd, color, col):
    tk.Button(btn_frame, text=text, command=cmd,
              bg=color, fg="black",
              width=12).grid(row=0, column=col, padx=8)

btn("START", start_assistant, "#00ffcc", 0)
btn("STOP", stop_assistant, "#ff4c4c", 1)
btn("CLEAR", clear_history, "#ffaa00", 2)
btn("SAVE", save_history, "#00ccff", 3)
btn("MODE", toggle_mode, "#aaaaaa", 4)

output = scrolledtext.ScrolledText(root,
                                   width=85,
                                   height=20,
                                   bg="#111827",
                                   fg="#00ffcc",
                                   insertbackground="white",
                                   font=("Consolas", 10),
                                   relief="flat")
output.pack(padx=10, pady=10)

root.mainloop()
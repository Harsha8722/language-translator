import tkinter as tk
from tkinter import ttk, filedialog
from PIL import Image, ImageTk
import easyocr
from deep_translator import GoogleTranslator
import speech_recognition as sr
import pyttsx3

# Window Setup
root = tk.Tk()
root.title("AI Language Translator")
root.geometry("900x700")
root.configure(bg="white")

# Voice Engine
engine = pyttsx3.init()

# OCR Reader (English only)
reader = easyocr.Reader(['en'])

image_path = None

languages = {
    "Auto Detect": "auto",
    "English": "en",
    "Hindi": "hi",
    "Tamil": "ta",
    "Kannada": "kn",
    "Telugu": "te",
    "Malayalam": "ml",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Chinese (Simplified)": "zh-cn",
    "Japanese": "ja",
    "Korean": "ko",
    "Arabic": "ar",
    "Russian": "ru",
    "Portuguese": "pt",
    "Italian": "it",
    "Bengali": "bn",
    "Gujarati": "gu",
    "Marathi": "mr",
    "Urdu": "ur",
    "Punjabi": "pa",
    "Thai": "th",
    "Vietnamese": "vi",
    "Turkish": "tr",
    "Persian": "fa",
    "Indonesian": "id",
    "Swahili": "sw",
    "Dutch": "nl",
    "Greek": "el",
    "Hebrew": "he",
    "Polish": "pl",
    "Czech": "cs"
}

def translate_text():
    text = input_text.get("1.0", tk.END).strip()
    if text == "":
        return

    src = languages[source_lang.get()]
    dest = languages[target_lang.get()]

    try:
        translated = GoogleTranslator(source=src, target=dest).translate(text)
    except Exception as e:
        translated = f"Translation Error: {e}"

    output_text.delete("1.0", tk.END)
    output_text.insert(tk.END, translated)


def upload_image():
    global image_path
    image_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])
    if image_path:
        img = Image.open(image_path)
        img = img.resize((250, 250))
        img = ImageTk.PhotoImage(img)
        image_label.config(image=img)
        image_label.image = img


def translate_image():
    global image_path
    if not image_path:
        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, "Upload image first")
        return

    output_text.delete("1.0", tk.END)
    output_text.insert(tk.END, "Reading text from image...")
    root.update()

    results = reader.readtext(image_path)
    extracted = ""
    for res in results:
        extracted += res[1] + "\n"

    src = languages[source_lang.get()]
    dest = languages[target_lang.get()]

    try:
        translated = GoogleTranslator(source=src, target=dest).translate(extracted)
    except Exception as e:
        translated = f"Translation Error: {e}"

    output_text.delete("1.0", tk.END)
    output_text.insert(tk.END, translated)


def voice_input():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        # Adjust for ambient noise to improve recognition accuracy
        r.adjust_for_ambient_noise(source, duration=1)
        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, "Listening...")
        audio = r.listen(source, phrase_time_limit=5)  # Limit listening to 5 seconds

    try:
        text = r.recognize_google(audio)
        input_text.delete("1.0", tk.END)
        input_text.insert(tk.END, text)
        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, "Voice recognized successfully.")
    except sr.UnknownValueError:
        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, "Sorry, could not understand the audio.")
    except sr.RequestError:
        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, "Could not request results; check your internet connection.")
    except Exception as e:
        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, f"Error: {e}")


def speak_text():
    text = output_text.get("1.0", tk.END)
    engine.say(text)
    engine.runAndWait()


def swap_languages():
    src = source_lang.get()
    tgt = target_lang.get()
    source_lang.set(tgt)
    target_lang.set(src)


def clear_all():
    input_text.delete("1.0", tk.END)
    output_text.delete("1.0", tk.END)
    image_label.config(image="")


# UI Layout

title = tk.Label(root, text="AI Language Translator",
                 font=("Segoe UI", 20, "bold"),
                 bg="white", fg="black")
title.pack(pady=10)

lang_frame = tk.Frame(root, bg="white")
lang_frame.pack(pady=10)

source_lang = ttk.Combobox(lang_frame, values=list(languages.keys()), width=30, state="readonly")
source_lang.set("English")
source_lang.grid(row=0, column=0, padx=10)

swap_btn = tk.Button(lang_frame, text="⇄ Swap", command=swap_languages)
swap_btn.grid(row=0, column=1, padx=10)

target_lang = ttk.Combobox(lang_frame, values=list(languages.keys()), width=30, state="readonly")
target_lang.set("Tamil")
target_lang.grid(row=0, column=2, padx=10)

input_label = tk.Label(root, text="Enter Text", bg="white", fg="black")
input_label.pack()

input_text = tk.Text(root, height=6, width=80, font=("Segoe UI", 11), bg="white", fg="black")
input_text.pack(pady=5)

btn_frame = tk.Frame(root, bg="white")
btn_frame.pack(pady=10)

translate_btn = tk.Button(btn_frame, text="Translate Text", command=translate_text, width=15)
translate_btn.grid(row=0, column=0, padx=10)

voice_btn = tk.Button(btn_frame, text="Voice Input", command=voice_input, width=15)
voice_btn.grid(row=0, column=1, padx=10)

speak_btn = tk.Button(btn_frame, text="Speak Output", command=speak_text, width=15)
speak_btn.grid(row=0, column=2, padx=10)

clear_btn = tk.Button(btn_frame, text="Clear", command=clear_all, width=15)
clear_btn.grid(row=0, column=3, padx=10)

image_frame = tk.Frame(root, bg="white")
image_frame.pack(pady=20)

upload_btn = tk.Button(image_frame, text="Upload Image", command=upload_image)
upload_btn.grid(row=0, column=0, padx=10)

img_translate_btn = tk.Button(image_frame, text="Translate Image", command=translate_image)
img_translate_btn.grid(row=0, column=1, padx=10)

image_label = tk.Label(root, bg="white")
image_label.pack()

output_label = tk.Label(root, text="Translated Output", bg="white", fg="black")
output_label.pack()

output_text = tk.Text(root, height=10, width=80, font=("Segoe UI", 11), bg="white", fg="black")
output_text.pack(pady=5)

root.mainloop()
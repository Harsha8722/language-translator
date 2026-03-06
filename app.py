import tkinter as tk
from tkinter import ttk, filedialog
from PIL import Image, ImageTk
import easyocr
from deep_translator import GoogleTranslator
import speech_recognition as sr
import pyttsx3

# ----------------------------
# Window Setup
# ----------------------------

root = tk.Tk()
root.title("AI Language Translator")
root.geometry("900x700")
root.configure(bg="white")

# ----------------------------
# Engines
# ----------------------------

engine = pyttsx3.init()
reader = easyocr.Reader(['en'])
recognizer = sr.Recognizer()

image_path = None
after_id = None

# ----------------------------
# Languages
# ----------------------------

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
    "Chinese": "zh-cn",
    "Japanese": "ja"
}

# ----------------------------
# Translation Logic
# ----------------------------

def perform_translation():

    text = input_text.get("1.0", tk.END).strip()

    if text == "":
        output_text.delete("1.0", tk.END)
        return

    src = languages[source_lang.get()]
    dest = languages[target_lang.get()]

    try:
        translated = GoogleTranslator(source=src, target=dest).translate(text)
    except Exception as e:
        translated = f"Translation Error: {e}"

    output_text.delete("1.0", tk.END)
    output_text.insert(tk.END, translated)


# ----------------------------
# Auto Translate Delay
# ----------------------------

def auto_translate(event=None):

    global after_id

    if after_id:
        root.after_cancel(after_id)

    after_id = root.after(600, perform_translation)


# ----------------------------
# Image Upload
# ----------------------------

def upload_image():

    global image_path

    image_path = filedialog.askopenfilename(
        filetypes=[("Image files","*.png *.jpg *.jpeg *.bmp")]
    )

    if image_path:

        img = Image.open(image_path)
        img = img.resize((200,200))
        img = ImageTk.PhotoImage(img)

        image_label.config(image=img)
        image_label.image = img


# ----------------------------
# Image Translation
# ----------------------------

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

    extracted = "\n".join([res[1] for res in results])

    src = languages[source_lang.get()]
    dest = languages[target_lang.get()]

    translated = GoogleTranslator(source=src, target=dest).translate(extracted)

    output_text.delete("1.0", tk.END)
    output_text.insert(tk.END, translated)


# ----------------------------
# Voice Input
# ----------------------------

def voice_input():

    try:

        with sr.Microphone() as source:

            recognizer.adjust_for_ambient_noise(source, duration=1)

            output_text.delete("1.0", tk.END)
            output_text.insert(tk.END, "Listening...")

            audio = recognizer.listen(source, phrase_time_limit=5)

        text = recognizer.recognize_google(audio)

        input_text.delete("1.0", tk.END)
        input_text.insert(tk.END, text)

        perform_translation()

    except sr.UnknownValueError:

        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, "Voice not recognized")

    except sr.RequestError:

        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, "Internet required for voice recognition")

    except Exception as e:

        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, f"Error: {e}")


# ----------------------------
# Speak Output
# ----------------------------

def speak_text():

    text = output_text.get("1.0", tk.END)

    engine.say(text)
    engine.runAndWait()


# ----------------------------
# Swap Languages
# ----------------------------

def swap_languages():

    src = source_lang.get()
    tgt = target_lang.get()

    source_lang.set(tgt)
    target_lang.set(src)

    perform_translation()


# ----------------------------
# Clear
# ----------------------------

def clear_all():

    input_text.delete("1.0", tk.END)
    output_text.delete("1.0", tk.END)
    image_label.config(image="")

# ----------------------------
# UI
# ----------------------------

title = tk.Label(
    root,
    text="AI Language Translator",
    font=("Segoe UI",22,"bold"),
    bg="white"
)

title.pack(pady=15)

# Language Selection

lang_frame = tk.Frame(root,bg="white")
lang_frame.pack(pady=10)

source_lang = ttk.Combobox(
    lang_frame,
    values=list(languages.keys()),
    width=25,
    state="readonly"
)

source_lang.set("English")
source_lang.grid(row=0,column=0,padx=10)

swap_btn = ttk.Button(
    lang_frame,
    text="⇄ Swap",
    command=swap_languages
)

swap_btn.grid(row=0,column=1,padx=10)

target_lang = ttk.Combobox(
    lang_frame,
    values=list(languages.keys()),
    width=25,
    state="readonly"
)

target_lang.set("Kannada")
target_lang.grid(row=0,column=2,padx=10)

# Input Text

input_label = tk.Label(
    root,
    text="Input Text",
    font=("Segoe UI",12,"bold"),
    bg="white"
)

input_label.pack(anchor="w",padx=40)

input_text = tk.Text(
    root,
    height=5,
    width=95,
    font=("Segoe UI",11),
    relief="solid",
    borderwidth=1
)

input_text.pack(padx=40,pady=10)

# Bind auto translation

input_text.bind("<KeyRelease>", auto_translate)
source_lang.bind("<<ComboboxSelected>>", auto_translate)
target_lang.bind("<<ComboboxSelected>>", auto_translate)

# Buttons

btn_frame = tk.Frame(root,bg="white")
btn_frame.pack(pady=10)

voice_btn = ttk.Button(btn_frame,text="Voice Input",command=voice_input,width=18)
voice_btn.grid(row=0,column=0,padx=10)

speak_btn = ttk.Button(btn_frame,text="Speak Output",command=speak_text,width=18)
speak_btn.grid(row=0,column=1,padx=10)

clear_btn = ttk.Button(btn_frame,text="Clear All",command=clear_all,width=18)
clear_btn.grid(row=0,column=2,padx=10)

# Image Section

image_frame = tk.Frame(root,bg="white")
image_frame.pack(pady=10)

upload_btn = ttk.Button(
    image_frame,
    text="Upload Image",
    command=upload_image,
    width=20
)

upload_btn.grid(row=0,column=0,padx=20)

img_translate_btn = ttk.Button(
    image_frame,
    text="Translate Image",
    command=translate_image,
    width=20
)

img_translate_btn.grid(row=0,column=1,padx=20)

image_label = tk.Label(root,bg="white")
image_label.pack(pady=10)

# Output

output_label = tk.Label(
    root,
    text="Translated Output",
    font=("Segoe UI",12,"bold"),
    bg="white"
)

output_label.pack(anchor="w",padx=40)

output_text = tk.Text(
    root,
    height=7,
    width=95,
    font=("Segoe UI",11),
    relief="solid",
    borderwidth=1
)

output_text.pack(padx=40,pady=10)

# Run

root.mainloop()
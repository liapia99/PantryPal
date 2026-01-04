#!/usr/bin/python3
"""
PantryPal - Full Working Program
• pico2wave TTS
• USB mic STT
• AI recipe generator (strict JSON)
• LCD faces (o-o, >-<, ^-^)
• Timers
• Sounds (startup, timer_done, recipe_done)
• Continuous interaction
"""
import os
import sys
import time
import re
import json
import subprocess
import hashlib
from typing import Optional
from datetime import datetime
import speech_recognition as sr
from openai import OpenAI
from dotenv import load_dotenv


from PIL import Image, ImageDraw, ImageFont


# ------------------------------------------------------
# LCD DRIVER
# ------------------------------------------------------
LCD_DRIVER_PATH = "/home/piascikj/LCD_Module_RPI_code/RaspberryPi/python"
sys.path.append(LCD_DRIVER_PATH)
from lib import LCD_2inch

# ------------------------------------------------------
# LOAD ENV
# ------------------------------------------------------
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ------------------------------------------------------
# SOUND FILES
# ------------------------------------------------------
STARTUP_SOUND = "startup.wav"
TIMER_DONE_SOUND = "timer_done.wav"
RECIPE_DONE_SOUND = "recipe_done.wav"

# ------------------------------------------------------
# SETUP LCD
# ------------------------------------------------------
disp = LCD_2inch.LCD_2inch()
disp.Init()
disp.clear()
disp.bl_DutyCycle(50)

# ------------------------------------------------------
# FACE EXPRESSIONS
# ------------------------------------------------------
FACE_DEFAULT = "O-O"
FACE_THINKING = ">-<"
FACE_HAPPY = "^-^"

def draw_face(face_text):
    img = Image.new("RGB", (320, 240), "black")
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("/home/piascikj/.fonts/Gaegu-Bold.ttf", 80)
    except:
        font = ImageFont.load_default()
        
    w, h = draw.textbbox((0,0), face_text, font=font)[2:]
    draw.text(((320-w)/2, (240-h)/2), face_text, font=font, fill="white")
    disp.ShowImage(img)

def face_default():
    draw_face(FACE_DEFAULT)

def face_thinking():
    draw_face(FACE_THINKING)

def face_happy():
    draw_face(FACE_HAPPY)

# ------------------------------------------------------
# LCD TEXT
# ------------------------------------------------------
def draw_text_center(text, size=28):
    img = Image.new("RGB", (320,240), "black")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/home/piascikj/.fonts/Gaegu-Bold.ttf", size)
    except:
        font = ImageFont.load_default()

    w, h = draw.textbbox((0,0), text, font=font)[2:]
    draw.text(((320-w)/2, (240-h)/2), text, font=font, fill="white")
    disp.ShowImage(img)

def draw_timer(seconds, label="Timer"):
    img = Image.new("RGB", (320,240), "black")
    draw = ImageDraw.Draw(img)

    try:
        timer_font = ImageFont.truetype("/home/piascikj/.fonts/Gaegu-Bold.ttf", 60)
        label_font = ImageFont.truetype("/home/piascikj/.fonts/Gaegu-Bold.ttf", 24)
    except:
        timer_font = ImageFont.load_default()
        label_font = ImageFont.load_default()

    m = seconds // 60
    s = seconds % 60
    timer_txt = f"{m:02d}:{s:02d}"

    label_w, label_h = draw.textbbox((0,0), label, font=label_font)[2:]
    draw.text(((320-label_w)/2, 60), label, font=label_font, fill="white")

    timer_w, timer_h = draw.textbbox((0,0), timer_txt, font=timer_font)[2:]
    draw.text(((320-timer_w)/2, (240-timer_h)/2 + 20), timer_txt, font=timer_font, fill="white")

    disp.ShowImage(img)


# ------------------------------------------------------
# TTS
# ------------------------------------------------------
TTS_CACHE_DIR = os.path.join(os.path.dirname(__file__), 'tts_cache')
os.makedirs(TTS_CACHE_DIR, exist_ok=True)

class TextToSpeech:
    def __init__(self):
        self.cache_dir = TTS_CACHE_DIR

    def speak(self, text, sound=None, voice="en-US", lang="en-US"):
        if sound:
            try:
                subprocess.run(["aplay", sound], check=False, timeout=5)
            except:
                pass

        print("🤖:", text)

        if not text or not text.strip():
            return None

        try:
            text_hash = hashlib.md5(text.encode()).hexdigest()[:8]
            safe_text = re.sub(r'[^\w\s-]', '', text)[:30].replace(' ', '_')
            audio_file = os.path.join(self.cache_dir, f"{safe_text}_{text_hash}.wav")

            if os.path.exists(audio_file):
                try:
                    subprocess.run(["paplay", audio_file], check=False, timeout=10)
                    return audio_file
                except:
                    pass

            result = subprocess.run(
                ["pico2wave", "-w", audio_file, "-l", lang, text],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0 and os.path.exists(audio_file):
                subprocess.run(["paplay", audio_file], check=False, timeout=10)
                return audio_file

        except Exception as e:
            print("TTS ERROR:", e)

        return None


# ------------------------------------------------------
# STT
# ------------------------------------------------------
USB_MIC_NAME = "USB"

class SpeechToText:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = self._get_mic()
        self._calibrate()

    def _get_mic(self):
        names = sr.Microphone.list_microphone_names()
        for i, n in enumerate(names):
            if USB_MIC_NAME.lower() in n.lower():
                return sr.Microphone(device_index=i)
        return sr.Microphone()

    def _calibrate(self):
        try:
            with self.microphone as src:
                self.recognizer.adjust_for_ambient_noise(src, duration=1)
        except:
            pass

    def listen(self, timeout=12, phrase_time_limit=8):
        try:
            with self.microphone as src:
                audio = self.recognizer.listen(src, timeout=timeout, phrase_time_limit=phrase_time_limit)
            return self.recognizer.recognize_google(audio)
        except:
            return None

# ------------------------------------------------------
# PARSE TIME
# ------------------------------------------------------
def parse_time_to_seconds(time_text):
    if not time_text:
        return None
    t = time_text.lower().strip()
    sec = 0
    h = re.search(r'(\d+)\s*(hour|hr|h)', t)
    m = re.search(r'(\d+)\s*(minute|min|m)', t)
    s = re.search(r'(\d+)\s*(second|sec|s)', t)
    if h: sec += int(h.group(1))*3600
    if m: sec += int(m.group(1))*60
    if s: sec += int(s.group(1))
    if sec == 0:
        n = re.search(r'(\d+)', t)
        if n: sec = int(n.group(1))*60
    return sec or None

# (content continues, truncated due to length)






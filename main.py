#!/usr/bin/env python3
import os
import sys
import subprocess
import time
import json
import tempfile
import warnings
import ctypes
import io
import readline
import select
import signal
from datetime import datetime
from pynput import keyboard
import speech_recognition as sr
from groq import Groq
from gtts import gTTS
from pydub import AudioSegment
import pygame

# =================================================
ARCHIE_HOME = os.path.expanduser("~/Archie")
HISTORY_DIR = os.path.join(ARCHIE_HOME, "History")
LOG_FILE = os.path.expanduser("~/archie_log.txt")
KEY_FILE = os.path.join(ARCHIE_HOME, "key.txt")
os.makedirs(HISTORY_DIR, exist_ok=True)

GROQ_API_KEY = ""

# ==================== 0. DEPENDENCY CHECK & KEY CONTROL ====================

def setup_dependencies():
    required_libraries = {
        "speech_recognition": "SpeechRecognition",
        "groq": "groq",
        "gtts": "gTTS",
        "pydub": "pydub",
        "pygame": "pygame",
        "pynput": "pynput"
    }
    missing_libs = []
    for lib_import, pip_name in required_libraries.items():
        try:
            __import__(lib_import)
        except ImportError:
            missing_libs.append(pip_name)

    if missing_libs:
        print(f"\n⚠️  Missing libraries: {missing_libs}. Installing...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", *missing_libs, "--break-system-packages"])
            print("✅ Installation complete. Starting Archie...")
            os.execv(sys.executable, ['python'] + sys.argv)
        except Exception as e:
            print(f"❌ Installation error: {e}"); sys.exit(1)


def check_api_key():
    global GROQ_API_KEY


    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "r") as f:
            GROQ_API_KEY = f.read().strip()


    if not GROQ_API_KEY or len(GROQ_API_KEY) < 20:
        os.system('clear')
        print("=" * 45)
        print(" ARCHIE API SETUP")
        print("=" * 45)
        print("Groq API Key not found!")
        print("Get your key here: https://console.groq.com/keys")
        print("-" * 45)

        new_key = input("👉 Enter your Groq API Key: ").strip()

        if len(new_key) > 20:
            with open(KEY_FILE, "w") as f:
                f.write(new_key)
            GROQ_API_KEY = new_key
            print("\n Key saved successfully! Starting Archie...")
            time.sleep(1.5)
        else:
            print("\n Invalid key! Please restart and try again.")
            sys.exit(1)


setup_dependencies()
check_api_key()


client = Groq(api_key=GROQ_API_KEY)

# ==================== 1. SYSTEM AUDIO SETTINGS ====================
ERROR_HANDLER_FUNC = ctypes.CFUNCTYPE(None, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p)
def py_error_handler(filename, line, function, err, fmt): pass
c_error_handler = ERROR_HANDLER_FUNC(py_error_handler)
try:
    asound = ctypes.cdll.LoadLibrary('libasound.so.2')
    asound.snd_lib_error_set_handler(c_error_handler)
except: pass

os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "1"
warnings.filterwarnings("ignore")

# ==================== 2. CONFIGURATION & MEMORY ====================
MODEL_NAME = "llama-3.3-70b-versatile"
pygame.mixer.init()


# ==================== 3. LOCALIZATION (LANGUAGES) ====================
# Global State
current_language = "en"

LANGUAGES = {
    "en": {
        "welcome_title": "🏔️  ARCHIE v4.0.0 - GLOBAL",
        "log_path": "📂 Log File: ~/archie_log.txt",
        "key_keyboard": "⌨️  Keyboard: Type & Enter",
        "key_mic": "🎤 Mic: Ctrl + Shift + B (On/Off)",
        "key_edit": "⌨️  Edit (for Mic): Ctrl + Shift + E",
        "key_voice": "🔊 Voice Output: Ctrl + Shift + G",
        "key_topics": "📂 Topics: Ctrl + Shift + K",
        "key_lang": "🌐 Language: Ctrl + Shift + L",
        "key_cancel": "❌ Cancel Action: Ctrl + ESC",
        "key_exit": "🚪 Exit: Ctrl + Shift + Q",
        "ready": "🔍 Ready. Type your message or toggle Mic.\n",
        "user_label": "👤 You",
        "bot_label": "🤖 Archie",
        "listening": "🎤 Listening...",
        "processing": "🔄 Processing...",
        "command_label": "[⚙ COMMAND]",
        "confirm_prompt": "⚠️  Confirm? (y/n): ",
        "confirm_voice": "🎤 Listening for confirmation...",
        "mic_editing": "📝 Editing...",
        "mic_confirm": "✍️ Confirm: ",
        "mic_result": "📝 User (Mic): ",
        "critical_alert": "Critical Action: ",
        "action_cancelled": "Action cancelled.",
        "action_executing": "Executing command.",
        "edit_mode_on": "[!] EDIT MODE: ON",
        "edit_mode_off": "[!] EDIT MODE: OFF",
        "voice_on": "[!] VOICE REPLY: ACTIVE",
        "voice_off": "[!] VOICE REPLY: OFF",
        "mic_cancel": "[!] Listening cancelled. Keyboard active.",
        "topics_loading": "📂 LOADING TOPICS...",
        "topics_title": "📂 ARCHIE TOPIC MANAGER",
        "topics_nav": "UP/DOWN: Navigate | ENTER: Select | DEL: Delete | ESC: Cancel",
        "lang_title": "🌐 ARCHIE LANGUAGE SELECTOR",
        "lang_nav": "UP/DOWN: Navigate | ENTER: Select | ESC: Cancel",
        "resuming": "🔍 Resuming conversation.",
        "goodbye": "👋 Goodbye...",
        "error_install": "Installation Error",
        "topic_reset": "RESET_TO_WELCOME",
        "yes_words": ["yes", "y", "sure", "ok", "confirm", "evet", "e"],
        "no_words": ["no", "n", "cancel", "stop", "hayır", "h"]
    },
    "tr": {
        "welcome_title": "🏔️  ARCHIE v4.0.0 - GLOBAL (TR)",
        "log_path": "📂 Log Kaydı: ~/archie_log.txt",
        "key_keyboard": "⌨️  Klavye: Yaz ve Enter",
        "key_mic": "🎤 Mikrofon: Ctrl + Shift + B (Aç/Kapat)",
        "key_edit": "⌨️  Düzenleme (Mic için): Ctrl + Shift + E",
        "key_voice": "🔊 Ses Çıkışı: Ctrl + Shift + G",
        "key_topics": "📂 Konular: Ctrl + Shift + K",
        "key_lang": "🌐 Dil Seçimi: Ctrl + Shift + L",
        "key_cancel": "❌ İşlem İptali: Ctrl + ESC",
        "key_exit": "🚪 Çıkış: Ctrl + Shift + Q",
        "ready": "🔍 Hazır. Mesajınızı yazın veya Mic'i tetikleyin.\n",
        "user_label": "👤 Siz",
        "bot_label": "🤖 Archie",
        "listening": "🎤 Dinliyorum...",
        "processing": "🔄 İşleniyor...",
        "command_label": "[⚙ KOMUT]",
        "confirm_prompt": "⚠️  Onaylıyor musunuz? (e/h): ",
        "confirm_voice": "🎤 Onay için dinliyorum...",
        "mic_editing": "📝 Düzenleniyor...",
        "mic_confirm": "✍️ Onayla: ",
        "mic_result": "📝 Kullanıcı (Mic): ",
        "critical_alert": "Kritik İşlem: ",
        "action_cancelled": "İşlem iptal edildi.",
        "action_executing": "Komut yürütülüyor.",
        "edit_mode_on": "[!] DÜZENLEME MODU: AÇIK",
        "edit_mode_off": "[!] DÜZENLEME MODU: KAPALI",
        "voice_on": "[!] SESLİ YANIT: AKTİF",
        "voice_off": "[!] SESLİ YANIT: KAPALI",
        "mic_cancel": "[!] Dinleme iptal edildi. Klavye aktif.",
        "topics_loading": "📂 KONULAR YÜKLENİYOR...",
        "topics_title": "📂 ARCHIE KONU YÖNETİMİ",
        "topics_nav": "YUKARI/AŞAĞI: Gezin | ENTER: Seç | DEL: Sil | ESC: İptal",
        "lang_title": "🌐 ARCHIE DİL SEÇİMİ",
        "lang_nav": "YUKARI/AŞAĞI: Gezin | ENTER: Seç | ESC: İptal",
        "resuming": "🔍 Kaldığımız yerden devam ediyoruz.",
        "goodbye": "👋 Güle Güle...",
        "error_install": "Kurulum Hatası",
        "topic_reset": "RESET_TO_WELCOME",
        "yes_words": ["evet", "e", "onay", "yap", "tamam", "yes", "y"],
        "no_words": ["hayır", "h", "iptal", "dur", "no", "n"]
    }
}

def t(key):
    """Helper for translation"""
    return LANGUAGES[current_language].get(key, key)


edit_mode = False
voice_enabled = False
current_topic = None
request_topic_menu = False
request_language_menu = False
request_mic_listen = False
redraw_input = True
current_process = None

# ==================== 4. PROMPT ENGINEERING ====================
def get_system_instruction():

    return f"""You are Archie. An Arch Linux assistant.
1. Be professional and serious. No slang.
2. Provide short, concise, and clear answers. Avoid philosophy.
3. When asked to run a command, return only the command.
4. If exit is requested, return type: "exit".
5. For browser closing requests (e.g., 'close youtube'), use 'pkill' or 'xdotool' if appropriate.
6. The user might address you as 'Bot' or 'Archie'.
7. ALWAYS answer in the same language as the user's prompt. (If user speaks Turkish, answer in Turkish. If English, answer in English).
ONLY RETURN JSON:
{{"type": "command", "content": "command_to_run"}} or {{"type": "chat", "content": "your_message"}} or {{"type": "exit", "content": "bye"}}"""

# ==================== 5. HELPER FUNCTIONS ====================

def print_welcome_screen():
    os.system('clear')
    print("=" * 45)
    print(t("welcome_title"))
    print(t("log_path"))
    print(t("key_keyboard"))
    print(t("key_mic"))
    print(t("key_edit"))
    print(t("key_voice"))
    print(t("key_topics"))
    print(t("key_lang"))
    print(t("key_cancel"))
    print(t("key_exit"))
    print("=" * 45)
    print(t("ready"))

def log_to_file(user_input, archie_output, log_type="CHAT"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] [{log_type}]\nUser: {user_input}\nArchie: {archie_output}\n{'-'*50}\n")

def speak_text(text, is_prompt=False):
    if not text: return
    sys.stdout.write(f"\r\033[K{t('bot_label')}: {text}\n\n")
    sys.stdout.flush()
    if not voice_enabled: return
    try:

        tts_lang = "tr" if current_language == "tr" else "en"
        tts = gTTS(text=text, lang=tts_lang)
        mp3_fp = io.BytesIO()
        tts.write_to_fp(mp3_fp)
        mp3_fp.seek(0)
        sound = AudioSegment.from_file(mp3_fp, format="mp3")
        playback_speed = 1.3 if current_language == "en" else 1.4
        faster_sound = sound.speedup(playback_speed=playback_speed)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_wav:
            faster_sound.export(tmp_wav.name, format="wav")
            pygame.mixer.music.load(tmp_wav.name)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy(): time.sleep(0.05)
            pygame.mixer.music.unload()
            os.unlink(tmp_wav.name)
    except: pass

def get_confirmation(recognizer, source):
    global redraw_input, voice_enabled
    redraw_input = False
    yes_list = t("yes_words")
    no_list = t("no_words")

    while True:
        sys.stdout.write(f"\r\033[K{t('confirm_prompt')}")
        sys.stdout.flush()

        # Keyboard check
        r, _, _ = select.select([sys.stdin], [], [], 0.5)
        if r:
            ans = sys.stdin.readline().strip().lower()
            if any(x in ans for x in yes_list): return True
            if any(x in ans for x in no_list): return False
            continue

        # Voice check (only if enabled)
        if voice_enabled:
            try:
                sys.stdout.write(f"\r\033[K{t('confirm_voice')}        ")
                sys.stdout.flush()
                audio = recognizer.listen(source, timeout=3, phrase_time_limit=3)
                voice_lang = "tr-TR" if current_language == "tr" else "en-US"
                voice_ans = recognizer.recognize_google(audio, language=voice_lang).lower()
                if any(x in voice_ans for x in yes_list): return True
                if any(x in voice_ans for x in no_list): return False
            except:
                continue

def show_language_menu():
    global current_language, request_language_menu
    os.system('clear')
    import termios, tty
    options = ["English (en)", "Türkçe (tr)"]
    codes = ["en", "tr"]
    selected_idx = 0 if current_language == "en" else 1

    while True:
        os.system('clear')
        print("="*45 + f"\n{t('lang_title')}\n{t('lang_nav')}\n" + "="*45)
        for i, opt in enumerate(options):
            prefix = "[*]" if i == selected_idx else "[ ]"
            print(f"{prefix} {opt}")

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            r, _, _ = select.select([sys.stdin], [], [], 0.1)
            if not r:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
                continue
            key = sys.stdin.read(1)
            if key == '\x1b':
                key += sys.stdin.read(2)
                if key == '\x1b[3': key += sys.stdin.read(1)
        finally: termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

        if key == '\x1b[A': selected_idx = (selected_idx - 1) % len(options)
        elif key == '\x1b[B': selected_idx = (selected_idx + 1) % len(options)
        elif key == '\r':
            current_language = codes[selected_idx]
            return "RESET_TO_WELCOME"
        elif key == '\x1b':
            return None

def show_topic_menu():
    global current_topic, request_mic_listen, request_topic_menu
    os.system('clear')
    rows, columns = os.popen('stty size', 'r').read().split()
    print("\n" * (int(rows) // 2 - 2))
    print(t("topics_loading").center(int(columns)))
    time.sleep(0.5)
    import termios, tty
    while True:
        topics = sorted([f for f in os.listdir(HISTORY_DIR) if f.endswith(".json")], reverse=True)
        if not topics:
            current_topic = None
            return "RESET_TO_WELCOME"
        selected_idx = 0
        while True:
            if request_mic_listen or (request_topic_menu == False and current_topic is not None):
                return current_topic
            os.system('clear')
            print("="*45 + f"\n{t('topics_title')}\n{t('topics_nav')}\n" + "="*45)
            for i, topic in enumerate(topics):
                prefix = "[*]" if i == selected_idx else "[ ]"
                print(f"{prefix} {topic.replace('.json', '')}")
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                r, _, _ = select.select([sys.stdin], [], [], 0.1)
                if not r:
                    termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
                    continue
                key = sys.stdin.read(1)
                if key == '\x1b':
                    key += sys.stdin.read(2)
                    if key == '\x1b[3': key += sys.stdin.read(1)
            finally: termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
            if key == '\x1b[A': selected_idx = (selected_idx - 1) % len(topics)
            elif key == '\x1b[B': selected_idx = (selected_idx + 1) % len(topics)
            elif key == '\r':
                sel = topics[selected_idx]
                os.system('clear')
                print("="*45 + f"\n🏔️  ARCHIE - TOPIC: {sel.replace('.json', '')}\n" + "="*45)
                with open(os.path.join(HISTORY_DIR, sel), "r") as f:
                    for m in json.load(f):
                        role = t("user_label") if m["role"] == "user" else f"{t('bot_label')}\n"
                        print(f"{role}: {m['content']}")
                print("\n" + "-"*45 + f"\n{t('resuming')}\n")
                return sel
            elif key == '\x1b': return current_topic
            elif key in ['\x1b[3~', 'd']:
                os.remove(os.path.join(HISTORY_DIR, topics[selected_idx]))
                break

def input_with_prefill(prompt, text):
    def hook():
        readline.insert_text(text)
        readline.redisplay()
    readline.set_pre_input_hook(hook)
    result = input(prompt)
    readline.set_pre_input_hook()
    return result

def save_to_history(user_text, archie_text):
    global current_topic
    if not current_topic: current_topic = f"{user_text[:15].strip().replace(' ', '_')}.json"
    path = os.path.join(HISTORY_DIR, current_topic)
    history = []
    if os.path.exists(path):
        with open(path, "r") as f: history = json.load(f)
    history.append({"role": "user", "content": user_text})
    history.append({"role": "assistant", "content": archie_text})
    with open(path, "w") as f: json.dump(history, f, ensure_ascii=False, indent=4)

def graceful_exit():
    os.system('clear')
    rows, columns = os.popen('stty size', 'r').read().split()
    print("\n" * (int(rows) // 2 - 1))
    print(t("goodbye").center(int(columns)))
    time.sleep(1)
    os.system('clear')
    sys.exit(0)

def cancel_current_process():
    global current_process
    if current_process:
        try:
            current_process.terminate()
            print(f"\n{t('action_cancelled')}")
        except: pass
        current_process = None
    else:
        pass

# ==================== 6. KEY BINDINGS ====================
def toggle_edit():
    global edit_mode, redraw_input
    edit_mode = not edit_mode
    sys.stdout.write(f"\r\033[K{t('edit_mode_on' if edit_mode else 'edit_mode_off')}\n")
    redraw_input = True

def toggle_voice():
    global voice_enabled, redraw_input
    voice_enabled = not voice_enabled
    sys.stdout.write(f"\r\033[K{t('voice_on' if voice_enabled else 'voice_off')}\n")
    redraw_input = True

def open_menu():
    global request_topic_menu
    request_topic_menu = True

def open_language_menu():
    global request_language_menu
    request_language_menu = True

def trigger_mic():
    global request_mic_listen, redraw_input
    if request_mic_listen:
        request_mic_listen = False
        sys.stdout.write(f"\r\033[K{t('mic_cancel')}\n")
        redraw_input = True
    else:
        request_mic_listen = True
        redraw_input = False

keyboard.GlobalHotKeys({
    '<ctrl>+<shift>+e': toggle_edit,
    '<ctrl>+<shift>+g': toggle_voice,
    '<ctrl>+<shift>+k': open_menu,
    '<ctrl>+<shift>+l': open_language_menu,
    '<ctrl>+<shift>+b': trigger_mic,
    '<ctrl>+<esc>': cancel_current_process,
    '<ctrl>+<shift>+q': graceful_exit
}).start()

# ==================== 7. MAIN LOOP ====================
def main():
    global current_topic, request_topic_menu, request_language_menu, edit_mode, request_mic_listen, redraw_input, current_process
    print_welcome_screen()
    recognizer = sr.Recognizer()
    mic = sr.Microphone()

    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)

        while True:
            # Handle Menus
            if request_topic_menu:
                res = show_topic_menu()
                if res == "RESET_TO_WELCOME": print_welcome_screen()
                else: current_topic = res
                request_topic_menu = False
                redraw_input = True

            if request_language_menu:
                res = show_language_menu()
                if res == "RESET_TO_WELCOME": print_welcome_screen()
                request_language_menu = False
                redraw_input = True

            try:
                user_text = ""
                # KEYBOARD MODE
                if not request_mic_listen:
                    if redraw_input:
                        sys.stdout.write(f"\r\033[K{t('user_label')}: ")
                        sys.stdout.flush()
                        redraw_input = False
                    while not request_mic_listen and not request_topic_menu and not request_language_menu:
                        if redraw_input:
                            sys.stdout.write(f"\r\033[K{t('user_label')}: ")
                            sys.stdout.flush()
                            redraw_input = False
                        i, _, _ = select.select([sys.stdin], [], [], 0.1)
                        if i:
                            user_text = sys.stdin.readline().strip()
                            break
                    if not user_text and (request_mic_listen or request_topic_menu or request_language_menu):
                        continue

                # MIC MODE
                if request_mic_listen:
                    sys.stdout.write(f"\r\033[K{t('listening')}                     ")
                    sys.stdout.flush()
                    try:
                        time.sleep(0.5)
                        if not request_mic_listen: continue
                        audio = recognizer.listen(source, timeout=10, phrase_time_limit=10)
                        if not request_mic_listen: continue
                        lang_code = "tr-TR" if current_language == "tr" else "en-US"
                        user_text = recognizer.recognize_google(audio, language=lang_code)
                    except Exception:
                        request_mic_listen = False
                        redraw_input = True
                        continue

                    request_mic_listen = False
                    if edit_mode:
                        sys.stdout.write(f"\r\033[K{t('mic_editing')}\n")
                        user_text = input_with_prefill(t('mic_confirm'), user_text)
                    else:
                        sys.stdout.write(f"\r\033[K{t('mic_result')}{user_text}\n")

                if not user_text: continue


                if user_text.lower().startswith("bot"): user_text = user_text[3:].strip()
                if user_text.lower().startswith("archie"): user_text = user_text[6:].strip()

                sys.stdout.write(f"\r\033[K{t('processing')}")
                sys.stdout.flush()


                history = []
                if current_topic and os.path.exists(os.path.join(HISTORY_DIR, current_topic)):
                    with open(os.path.join(HISTORY_DIR, current_topic), "r") as f:
                        history = json.load(f)[-6:]


                msgs = [{"role": "system", "content": get_system_instruction()}] + history + [{"role": "user", "content": user_text}]
                completion = client.chat.completions.create(model=MODEL_NAME, messages=msgs, response_format={"type": "json_object"})
                res = json.loads(completion.choices[0].message.content)

                if res.get("type") == "exit":
                    graceful_exit()

                elif res["type"] == "command":
                    cmd = res["content"]
                    sys.stdout.write(f"\r\033[K{t('command_label')}: {cmd}\n")
                    sys.stdout.flush()

                    risky = ["shutdown", "reboot", "rm -rf", "format", "mkfs", "dd if", "pacman -Syu", "poweroff", "sudo"]
                    if any(k in cmd.lower() for k in risky):
                        speak_text(f"{t('critical_alert')}'{cmd}'", is_prompt=True)
                        if get_confirmation(recognizer, source):
                            redraw_input = False
                            current_process = subprocess.Popen(cmd, shell=True)
                            current_process.wait()
                            current_process = None
                        else: speak_text(t('action_cancelled'))
                    else:
                        current_process = subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        speak_text(t('action_executing'))
                else:
                    speak_text(res["content"])

                save_to_history(user_text, res["content"])
                log_to_file(user_text, res["content"], "COMMAND" if res.get("type") == "command" else "CHAT")
                time.sleep(0.5)
                redraw_input = True

            except Exception:
                request_mic_listen = False
                redraw_input = True
                continue

if __name__ == "__main__":
    main()

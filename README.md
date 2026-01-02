# 🏔️ Archie Global - Arch Linux Assistant (v4.0.0)

Archie is a professional, voice-enabled AI assistant specifically designed for Arch Linux enthusiasts. It combines the power of Groq (Llama 3.3) with local system execution capabilities to provide a seamless terminal experience.

---

## ⚠️ YASAL UYARI / DISCLAIMER (IMPORTANT)

**TR:** Bu yazılım sistem komutlarını yürütme yeteneğine sahiptir. Kullanım sırasında oluşabilecek veri kaybı, sistem arızası veya donanım hasarlarından **geliştirici sorumlu tutulamaz.** Tüm sorumluluk kullanıcıya aittir. Kritik komutlar (`sudo`, `rm -rf` vb.) için onay mekanizması mevcuttur ancak son karar kullanıcıdadır.

**EN:** This software has the ability to execute system commands. The **developer is not responsible** for any data loss, system failure, or hardware damage that may occur during use. The user assumes all risks. A confirmation mechanism is available for critical actions, but the final decision belongs to the user.

---

## ✨ Features
- 🎤 **Hybrid Input:** Toggle between Microphone (Ctrl+Shift+B) and Keyboard modes.
- ⚙️ **Command Execution:** Run Arch Linux commands via natural language.
- 📂 **Topic Management:** Save, delete, and resume localized conversations.
- 🌐 **Dual Localization:** Full support for English and Turkish.
- 🛠️ **Self-Healer:** Automatically checks and installs missing Python libraries.
- 🔐 **Privacy:** API keys and logs are stored locally in your home directory.

## 🚀 Quick Start

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/yourusername/Archie.git](https://github.com/yourusername/Archie.git)
   cd Archie
   
2. Run Archie

python main.py or python3 main.py

Note: Archie will prompt you for a Groq API Key on the first run if not found.


⌨️ Hotkeys
Ctrl + Shift + B: Toggle Microphone

Ctrl + Shift + G: Toggle Voice Output

Ctrl + Shift + K: Topic Manager

Ctrl + Shift + L: Change Language

Ctrl + Shift + E: Edit Voice Input

Ctrl + ESC: Cancel Current Process

Ctrl + Shift + Q: Graceful Exit

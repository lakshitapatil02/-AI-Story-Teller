# 📖 AI Story Teller

Speak (or type) a story idea, pick a genre, and let Gemini turn it into a short story — narrated aloud with text-to-speech. Built with [Streamlit](https://streamlit.io/).

## ✨ Features

- 🎙️ **Voice input** — speak your idea into your microphone (local use only)
- ⌨️ **Text input** — or just type your idea
- 🧙 **8 genres** — Fantasy, Sci-Fi, Horror, Comedy, Mystery, Romance, Adventure, Bedtime/Kids
- 📝 **AI story generation** via Google's Gemini API
- 🔊 **Text-to-speech narration** via gTTS
- 📜 **Story history** — revisit past stories and their audio in the same session
- 🎨 Custom "magical storybook" theme

## 🧰 Requirements

- Python 3.9+
- A free [Gemini API key](https://aistudio.google.com/apikey)

### Python packages

```
streamlit
google-genai
SpeechRecognition
pyaudio
gTTS
python-dotenv
Pillow
pygame
```

## 🚀 Setup

1. **Clone the repo**

   ```bash
   git clone <your-repo-url>
   cd <your-repo-folder>
   ```

2. **Create a virtual environment (recommended)**

   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install streamlit google-genai SpeechRecognition gTTS python-dotenv Pillow pygame
   ```

   **Microphone support (`pyaudio`):**
   - **Windows:** `pip install pipwin && pipwin install pyaudio`
   - **macOS:** `brew install portaudio` then `pip install pyaudio`
   - **Linux:** `sudo apt-get install portaudio19-dev` then `pip install pyaudio`

4. **Add your API key**

   Create a `.env` file in the project root:

   ```
   GEMINI_API_KEY=your_actual_key_here
   ```

   Get a free key at [aistudio.google.com/apikey](https://aistudio.google.com/apikey).

   > ⚠️ Never commit your `.env` file. It's already excluded via `.gitignore`. Alternatively, you can paste your key directly into the sidebar at runtime.

5. **Run the app**

   ```bash
   streamlit run app.py
   ```

## 🎤 Note on microphone access

`SpeechRecognition` accesses your computer's **physical microphone**, so the "Speak" button only works when Streamlit is running **locally** (e.g. via VS Code or a terminal) — it will **not** work when the app is deployed to a remote server (e.g. Streamlit Community Cloud), since there's no way to access a visitor's mic from the server side. Typing your idea always works regardless of deployment.

## 📁 Project structure

```
.
├── app.py           # Main Streamlit app
├── .env             # Your API key (not committed)
├── .gitignore
└── README.md
```

## 🛠️ Tech stack

- [Streamlit](https://streamlit.io/) — UI framework
- [Google Gemini API](https://ai.google.dev/) — story generation
- [SpeechRecognition](https://pypi.org/project/SpeechRecognition/) — speech-to-text
- [gTTS](https://pypi.org/project/gTTS/) — text-to-speech
- [pygame](https://www.pygame.org/) — local audio playback

## 📄 License

Add your preferred license here (e.g. MIT).

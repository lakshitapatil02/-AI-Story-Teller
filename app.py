"""
AI Story Teller
---------------
Speak (or type) a story idea -> Gemini writes a story in your chosen genre ->
the app reads it aloud with text-to-speech.

Run with:  streamlit run app.py

Requirements (pip install):
    streamlit
    google-genai
    SpeechRecognition
    pyaudio          (needed by SpeechRecognition for mic access)
    gTTS
    python-dotenv
    Pillow
    pygame

Setup:
    1. Create a ".env" file next to this script:
           GEMINI_API_KEY=your_actual_key_here
    2. Get a free key from https://aistudio.google.com/apikey

Note on microphone access:
    SpeechRecognition listens to your computer's physical microphone, so this
    only works when Streamlit is running LOCALLY (e.g. in VS Code), not on a
    remote web server. On Windows, pyaudio installs easily via:
        pip install pipwin && pipwin install pyaudio
    On Mac:  brew install portaudio  then  pip install pyaudio
"""

import os
import io
import time
import tempfile
import datetime
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
# ---------------------------------------------------------------------------
# Page config + THEME (custom CSS for a "magical storybook" look)
# ---------------------------------------------------------------------------
st.set_page_config(page_title="AI Story Teller", page_icon="📖", layout="centered")
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700&family=Poppins:wght@400;600&display=swap');

    .stApp {
        background: linear-gradient(160deg, #1b1035 0%, #2d1b4e 40%, #3b1f57 70%, #1b1035 100%);
        color: #f3ecff;
    }

    h1.story-title {
        font-family: 'Cinzel Decorative', serif;
        text-align: center;
        font-size: 2.6rem;
        background: linear-gradient(90deg, #ffd86b, #ffb347, #ffd86b);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
        text-shadow: 0 0 25px rgba(255, 216, 107, 0.3);
    }

    p.story-subtitle {
        text-align: center;
        font-family: 'Poppins', sans-serif;
        color: #c9b8ff;
        margin-top: 0.2rem;
        margin-bottom: 1.5rem;
        font-size: 1rem;
    }

    .block-container {
        padding-top: 2rem;
    }
    /* Card-style containers */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 18px;
        border: 1px solid rgba(255, 216, 107, 0.25);
        padding: 0.5rem;
        backdrop-filter: blur(6px);
    }
    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #ff6ec7, #845ec2);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.6rem 1.2rem;
        font-weight: 600;
        font-family: 'Poppins', sans-serif;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
        box-shadow: 0 4px 14px rgba(132, 94, 194, 0.4);
    }
    .stButton > button:hover {
        transform: translateY(-2px) scale(1.02);
        box-shadow: 0 6px 20px rgba(255, 110, 199, 0.5);
    }
    /* Text areas / inputs */
    .stTextArea textarea,
    .stTextInput input,
    .stSelectbox div[data-baseweb="select"] > div {
        background-color: #2a1a4a !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        caret-color: #ffd86b !important;
        border-radius: 10px !important;
        border: 1px solid rgba(255, 216, 107, 0.3) !important;
    }

    .stTextArea textarea::placeholder,
    .stTextInput input::placeholder {
        color: #c9b8ff !important;
        opacity: 0.7 !important;
    }

    div[data-baseweb="popover"] li,
    div[data-baseweb="menu"] li {
        background-color: #2a1a4a !important;
        color: #ffffff !important;
    }

    .stSelectbox div[data-baseweb="select"] span {
        color: #ffffff !important;
    }

    /* Story output box */
    .story-box {
        background: rgba(255, 255, 255, 0.06);
        border-left: 4px solid #ffd86b;
        border-radius: 12px;
        padding: 1.5rem;
        font-family: 'Poppins', sans-serif;
        font-size: 1.05rem;
        line-height: 1.7;
        color: #fdf8ff;
        white-space: pre-wrap;
    }

    /* History items */
    .history-item {
        background: rgba(255,255,255,0.04);
        border-radius: 10px;
        padding: 0.8rem 1rem;
        margin-bottom: 0.6rem;
        border-left: 3px solid #845ec2;
    }

    .badge {
        display: inline-block;
        background: linear-gradient(90deg, #ffd86b, #ff9a5a);
        color: #2d1b4e;
        font-weight: 700;
        font-size: 0.75rem;
        padding: 2px 10px;
        border-radius: 999px;
        margin-right: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.markdown("<h1 class='story-title'>📖 AI Story Teller</h1>", unsafe_allow_html=True)
st.markdown(
    "<p class='story-subtitle'>Speak or type an idea — watch it bloom into a story, narrated aloud ✨</p>",
    unsafe_allow_html=True,
)
# ---------------------------------------------------------------------------
# Story genres
# ---------------------------------------------------------------------------
STORY_TYPES = {
    "Fantasy": "an enchanting fantasy story with magic, mythical creatures, and an epic quest",
    "Sci-Fi": "an imaginative science-fiction story involving futuristic technology, space, or AI",
    "Horror": "a suspenseful horror story with eerie atmosphere and a chilling twist",
    "Comedy": "a lighthearted, funny story full of witty humor and silly situations",
    "Mystery": "an intriguing mystery story with clues, suspense, and a satisfying reveal",
    "Romance": "a heartwarming romance story with emotional depth and a tender connection",
    "Adventure": "a thrilling adventure story full of action, exploration, and danger",
    "Bedtime / Kids": "a gentle, simple bedtime story suitable for children, with a kind moral lesson",
}

GENRE_EMOJI = {
    "Fantasy": "🧙", "Sci-Fi": "🚀", "Horror": "👻", "Comedy": "😂",
    "Mystery": "🕵️", "Romance": "💞", "Adventure": "🗺️", "Bedtime / Kids": "🌙",
}

# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []  # list of dicts: idea, genre, story, audio_path, time
if "current_idea" not in st.session_state:
    st.session_state.current_idea = ""
# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def listen_from_microphone() -> str:
    """Capture speech from the default microphone and convert to text."""
    import speech_recognition as sr

    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.6)
        audio = recognizer.listen(source, timeout=8, phrase_time_limit=20)
    text = recognizer.recognize_google(audio)
    return text
def generate_story(idea: str, genre: str, api_key: str) -> str:
    """Use Gemini to generate a story from the idea + genre."""
    from google import genai

    client = genai.Client(api_key=api_key)
    genre_desc = STORY_TYPES.get(genre, "an engaging story")

    prompt = (
        f"Write {genre_desc}. "
        f"Base the story on this idea: \"{idea}\". "
        "Keep it between 250 and 400 words, with a clear beginning, middle, and end. "
        "Make it vivid and engaging, suitable for being read aloud. "
        "Do not include a title heading or markdown formatting — just the story text."
    )
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return response.text.strip()


def text_to_speech_file(text: str) -> str:
    """Convert text to an mp3 file using gTTS, return the file path."""
    from gtts import gTTS

    tts = gTTS(text=text, lang="en")
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(tmp_file.name)
    return tmp_file.name


def play_audio(filepath: str):
    """Play an mp3 file using pygame mixer (blocking-free, local playback)."""
    import pygame

    pygame.mixer.init()
    pygame.mixer.music.load(filepath)
    pygame.mixer.music.play()


# ---------------------------------------------------------------------------
# Sidebar settings
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Settings")
    env_key = os.getenv("GEMINI_API_KEY", "")
    api_key_input = st.text_input("Gemini API Key", value=env_key, type="password")
    st.markdown("---")
    st.markdown("Get a free key: [aistudio.google.com/apikey](https://aistudio.google.com/apikey)")
    st.markdown("---")
    if st.button("🗑️ Clear Conversation History", use_container_width=True):
        st.session_state.history = []
        st.rerun()

# ---------------------------------------------------------------------------
# Input section
# ---------------------------------------------------------------------------
with st.container(border=True):
    st.subheader("💡 Your Story Idea")

    col1, col2 = st.columns([3, 1])
    with col1:
        idea_text = st.text_area(
            "Type your idea, or use the mic button →",
            value=st.session_state.current_idea,
            placeholder="e.g. A dragon who is afraid of fire",
            height=100,
            label_visibility="collapsed",
        )
    with col2:
        st.write("")
        st.write("")
        if st.button("🎙️ Speak", use_container_width=True):
            try:
                with st.spinner("Listening... speak now 🎤"):
                    spoken_text = listen_from_microphone()
                st.session_state.current_idea = spoken_text
                st.success(f"Heard: \"{spoken_text}\"")
                st.rerun()
            except Exception as e:
                st.error(f"⚠️ Could not capture speech: {e}")
    genre = st.selectbox(
        "Choose a story type",
        list(STORY_TYPES.keys()),
        format_func=lambda g: f"{GENRE_EMOJI.get(g, '')}  {g}",
    )
    generate_clicked = st.button("✨ Generate & Narrate Story", type="primary", use_container_width=True)
# ---------------------------------------------------------------------------
# Generation flow
# ---------------------------------------------------------------------------
if generate_clicked:
    idea_to_use = idea_text.strip()

    if not idea_to_use:
        st.warning("Please type or speak a story idea first.")
    elif not api_key_input:
        st.error("Please add your Gemini API key in the sidebar.")
    else:
        story_text, audio_path = None, None

        with st.spinner(f"Writing your {genre.lower()} story... 📝"):
            try:
                story_text = generate_story(idea_to_use, genre, api_key_input)
            except Exception as e:
                st.error(f"⚠️ Story generation failed: {e}")

        if story_text:
            with st.spinner("Generating narration audio... 🔊"):
                try:
                    audio_path = text_to_speech_file(story_text)
                except Exception as e:
                    st.error(f"⚠️ Text-to-speech failed: {e}")

            st.markdown(
                f"<span class='badge'>{GENRE_EMOJI.get(genre,'')} {genre}</span>",
                unsafe_allow_html=True,
            )
            st.markdown(f"<div class='story-box'>{story_text}</div>", unsafe_allow_html=True)

            if audio_path:
                st.audio(audio_path, format="audio/mp3")

            st.session_state.history.insert(
                0,
                {
                    "idea": idea_to_use,
                    "genre": genre,
                    "story": story_text,
                    "audio_path": audio_path,
                    "time": datetime.datetime.now().strftime("%H:%M:%S"),
                },
            )
            st.session_state.current_idea = ""

# ---------------------------------------------------------------------------
# Conversation history
# ---------------------------------------------------------------------------
if st.session_state.history:
    st.markdown("### 📜 Story History")
    for i, item in enumerate(st.session_state.history):
        with st.expander(f"{GENRE_EMOJI.get(item['genre'],'')} {item['genre']} — \"{item['idea'][:50]}\" ({item['time']})"):
            st.markdown(f"<div class='story-box'>{item['story']}</div>", unsafe_allow_html=True)
            if item.get("audio_path") and os.path.exists(item["audio_path"]):
                st.audio(item["audio_path"], format="audio/mp3")

st.markdown("---")
st.caption("Crafted with Gemini ✨ | Speech-to-Text via SpeechRecognition | Text-to-Speech via gTTS")

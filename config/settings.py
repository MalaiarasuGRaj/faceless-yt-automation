"""
YouTube Shorts Automation - Configuration
All settings in one place. Fill in your API keys.
"""

import os
from pathlib import Path

# Load .env file if python-dotenv is installed
try:
    from dotenv import load_dotenv
    _env_path = Path(__file__).resolve().parent.parent / ".env"
    if _env_path.exists():
        load_dotenv(_env_path)
except ImportError:
    pass  # python-dotenv is optional

# ============================================================
# PROJECT PATHS
# ============================================================
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
OUTPUT_DIR = BASE_DIR / "output"
TEMPLATES_DIR = BASE_DIR / "templates"
LOGS_DIR = BASE_DIR / "logs"

# Create dirs if missing
for d in [ASSETS_DIR, OUTPUT_DIR, TEMPLATES_DIR, LOGS_DIR]:
    d.mkdir(exist_ok=True)

# ============================================================
# FREE API KEYS (Get these for free)
# ============================================================

# Pexels - Free stock video/images
# Sign up: https://www.pexels.com/api/
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "QQiaLu3hY6CyKsB3JnttbUutfzGxwxXGeBBdkJ7UPszx8d5V1GhH2Hbx")

# Pixabay - Free stock video/images (backup)
# Sign up: https://pixabay.com/api/docs/
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY", "")

# YouTube Data API - Free quota (10,000 units/day)
# Setup: https://console.cloud.google.com
# Enable: YouTube Data API v3
# Create: OAuth 2.0 Client ID (Desktop app)
# Download: client_secret.json → put in config/ folder
YOUTUBE_CLIENT_SECRET_FILE = str(BASE_DIR / "config" / "client_secret.json")
YOUTUBE_TOKEN_FILE = str(BASE_DIR / "config" / "youtube_token.json")
YOUTUBE_CATEGORY_ID = "27"  # 27 = Education (best for personal finance/business case studies)


# ============================================================
# LOCAL AI (Ollama - 100% FREE)
# Install: https://ollama.com
# Then: ollama pull llama3.2:1b
# ============================================================
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2"
OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"

# ============================================================
# LANGUAGE SETTINGS
# ============================================================
CONTENT_LANGUAGE = "english"  # "hindi" or "english"
# Hindi me scripts likhega, Hinglish style (Hindi + English mix)
# Jo Indian audience ko sabse zyada pasand aata hai

# ============================================================
# FREE VOICE (edge-tts - Microsoft Edge TTS, completely free)
# pip install edge-tts
# ============================================================
VOICE_NAME = "en-US-GuyNeural"  # Hindi male - deep dramatic voice
# Other options:
# "hi-IN-SwaraNeural"         - Hindi female
# "en-US-ChristopherNeural"   - English male dramatic
# "en-US-JennyNeural"         - English female
# "en-IN-PrabhatNeural"       - Indian English male

# ============================================================
# VIDEO SETTINGS
# ============================================================
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920  # 9:16 vertical for Shorts
VIDEO_FPS = 30
VIDEO_MAX_DURATION = 59  # YouTube Shorts limit
VIDEO_TARGET_DURATION = 40  # Target length (longer = more watch time)
FONT_SIZE = 18  # Subtitle font size (smaller for Hindi = more readable)
FONT_COLOR = "white"
FONT_BORDER_COLOR = "black"
FONT_BORDER_WIDTH = 4
SUBTITLE_STYLE = "bold"  # bold subtitles for professional look
BACKGROUND_MUSIC_VOLUME = 0.12  # 12% volume for bg music (slightly louder)

# ============================================================
# CONTENT NICHES (Success Shortcuts - Mystery Focus)
# Weights are updated dynamically by analytics_engine.py
# based on real channel performance data.
# ============================================================
NICHES = [
    {
        "name": "Psychology of Money",
        "weight": 2.0,
        "keywords": ["behavioral economics", "money habits", "why people stay poor", "financial blind spots", "money psychology secrets"],
        "subreddits": ["personalfinance", "psychology", "BehavioralEconomics", "financialindependence"],
    },
    {
        "name": "Billionaire Case Studies",
        "weight": 1.5,
        "keywords": ["billionaire business decisions", "wealth building history", "how companies got rich", "strategic business moves"],
        "subreddits": ["investing", "entrepreneur", "business", "ValueInvesting"],
    },
    {
        "name": "Financial Mistakes",
        "weight": 1.5,
        "keywords": ["biggest financial mistakes", "money traps to avoid", "how supermarkets trick you", "credit card secrets"],
        "subreddits": ["personalfinance", "povertyfinance", "LifeProTips", "Frugal"],
    },
]

# ============================================================
# HOOK TYPE ROTATION WEIGHTS
# Controls which hook style the AI uses for each video.
# Prevents formula fatigue from over-using one pattern.
# ============================================================
HOOK_TYPE_WEIGHTS = {
    "negative": 0.05,      # Severely reduced to avoid spammy titles
    "statistical": 0.35,   # Increased - high performance for finance
    "curiosity_gap": 0.35, # Increased - good for psychology of money
    "real_news": 0.25,     # Increased - good for billionaire case studies
    "geographic": 0.00,    # Removed - irrelevant for finance
}

# ============================================================
# SCHEDULING
# All 4 videos are created at once, then uploaded to YouTube
# as SCHEDULED posts — laptop only needs to be on during
# the creation run. YouTube handles publishing automatically.
# ============================================================
VIDEOS_PER_DAY = 2             # REDUCED: Quality > quantity. 4 bad Shorts/day = 4x algorithm damage signals.
                               # Resume 4/day once avg views > 200.
SCHEDULE_INTERVAL_HOURS = 8   # 8-hour gap — only 2 peak slots: 1pm + 9pm IST
UPLOAD_HOUR_START = 13        # Skip the weak 9am slot (low CPM, low traffic)
UPLOAD_HOUR_END = 21          # Last video at 9:00 PM (highest CPM window)

# ── Research-backed optimal publish times (IST) ──────────────────────────
# Based on YouTube Shorts engagement data + India audience patterns:
#
#   9:00 AM  → Morning commuters + early risers. Low competition, algorithm
#               test pool is fresh. Good for curiosity/mystery hooks.
#
#   1:00 PM  → Lunch break. HIGHEST daily traffic window for Indian audience.
#               Peak CPM slot — advertisers are actively bidding at midday.
#               Best video of the day should go here.
#
#   6:00 PM  → Evening commute. Second-largest traffic spike. Viewers are
#               relaxed and in browse mode → higher completion rates.
#
#   9:00 PM  → Post-dinner prime time. Highest CPM window of the day
#               (advertisers pay 3-5× more at night). Long watch sessions.
#               Finance/money/tech niches earn the most at this slot.
#
# Why NOT 8am: Audience still waking up, lower CPM, weaker algorithm push.
# Why NOT 11pm+: Audience drops off sharply, algorithm deprioritizes late posts.
# ─────────────────────────────────────────────────────────────────────────
SCHEDULED_PUBLISH_HOURS_IST = [11, 13, 18, 21]  # 1pm (lunch peak) + 9pm (highest CPM). Only 2 slots until avg views > 200.

# ============================================================
# LOGGING
# ============================================================
LOG_FILE = str(LOGS_DIR / "automation.log")
LOG_LEVEL = "INFO"
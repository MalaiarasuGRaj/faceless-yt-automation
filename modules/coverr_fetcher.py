"""
Coverr + Pexels Satisfying Footage Fetcher
Fetches visually loopable, ASMR-style B-roll for YouTube Shorts.

Source priority:
  1. Coverr.co  — best loopable library, FREE (50 req/hr)
                  Requires a free API key: https://coverr.co → Profile → API Keys
                  Set COVERR_API_KEY in .env to enable.
  2. Pexels     — already integrated, falls back automatically with curated
                  satisfying/aesthetic search terms when Coverr is unavailable.

Why satisfying footage?
  Generic stock footage shows a keyword mismatch between the audio
  (e.g., "ancient Rome") and the visual (dark silhouette walking).
  The viewer's brain detects the mismatch and swipes away.
  Loopable/ASMR-style B-roll (flowing water, bokeh, fire, cave textures)
  is universally hypnotic — it holds attention regardless of topic,
  which directly boosts completion rate and watch time signals.
"""

import requests
import os
import time
import random
from pathlib import Path
from typing import List, Optional
from config.settings import COVERR_API_KEY, OUTPUT_DIR
from utils import get_logger

log = get_logger("coverr")

COVERR_API = "https://api.coverr.co/videos"

# ── Niche → preferred satisfying Pexels search terms ─────────────────────────
# Ordered by best visual match for the niche theme.
# These are used even when Coverr is active — they feed the Pexels fallback.
# ─────────────────────────────────────────────────────────────────────────────
NICHE_SATISFYING_MAP = {
    "Hidden Places & Mysteries": [
        "cave waterfall",
        "ancient stone ruins",
        "underground tunnel",
        "torch fire medieval",
        "deep ocean",
        "lava flow",
        "fog forest",
        "rain dark",
    ],
    "Billionaire Money Mindset": [
        "city skyline night",
        "coffee pour slow motion",
        "bokeh city lights",
        "luxury watch close up",
        "smoke whiskey glass",
        "ocean waves sunset",
    ],
    "AI Power Hacks": [
        "neon lights bokeh",
        "tunnel light speed",
        "abstract light waves",
        "city traffic night",
        "smoke swirl dark",
        "rain window glass",
    ],
    "Money Saving Secrets": [
        "coffee pour slow motion",
        "rain drops window",
        "flowing water stream",
        "ocean waves calm",
        "clouds time lapse",
        "bokeh green nature",
    ],
    "Easy Side Hustles": [
        "city lights bokeh",
        "coffee shop window rain",
        "sunset ocean waves",
        "flowing river",
        "clouds sunset",
        "forest path mist",
    ],
    "AI Wealth Generation": [
        "neon reflections rain",
        "tunnel light streak",
        "bokeh abstract",
        "smoke dark background",
        "city night rain",
        "flowing water dark",
    ],
}

# Global satisfying pool — used when niche map is exhausted or niche is unknown
SATISFYING_POOL_PEXELS = [
    "ocean waves slow motion",
    "rain drops macro",
    "flowing river water",
    "waterfall mist",
    "fire flames dark background",
    "sand dunes sunset",
    "fog forest morning",
    "clouds timelapse sunset",
    "snow falling slow motion",
    "lightning storm dark",
    "coffee pour close up",
    "smoke swirl slow motion",
    "ink water drop",
    "bokeh light blur",
    "city lights night rain",
    "neon signs reflection",
    "cave dark torch",
    "deep underwater ocean",
    "lava flowing volcanic",
    "aurora borealis night",
]


# ─────────────────────────────────────────────────────────────────────────────
# Coverr functions (requires COVERR_API_KEY in .env)
# ─────────────────────────────────────────────────────────────────────────────

def _coverr_available() -> bool:
    """Check whether a Coverr API key is configured."""
    return bool(COVERR_API_KEY and COVERR_API_KEY.strip())


def search_coverr(query: str, count: int = 3) -> List[dict]:
    """
    Search Coverr.co for loopable satisfying clips.
    Returns list of video dicts with download URLs.
    Silently skips if no API key is set.
    """
    if not _coverr_available():
        log.debug("Coverr API key not set — skipping Coverr search")
        return []

    headers = {
        "Authorization": f"Bearer {COVERR_API_KEY}",
        "User-Agent": "Mozilla/5.0",
    }
    params = {
        "keywords": query,
        "page": 1,
        "per_page": min(count * 2, 10),
    }

    try:
        resp = requests.get(COVERR_API, headers=headers, params=params, timeout=15)

        if resp.status_code == 401:
            log.warning("Coverr API key invalid or expired — falling back to Pexels satisfying mode")
            return []
        if resp.status_code != 200:
            log.warning(f"Coverr API returned {resp.status_code} for '{query}'")
            return []

        data = resp.json()
        hits = data.get("hits", [])
        videos = []

        for item in hits:
            sources = item.get("coverr:sources", [])
            mp4_url = None
            for src in sources:
                if src.get("type") == "video/mp4":
                    mp4_url = src.get("src")
                    break

            if not mp4_url:
                continue

            videos.append({
                "id": item.get("coverr:id", ""),
                "url": mp4_url,
                "duration": item.get("coverr:duration", 10),
                "width": item.get("coverr:width", 1920),
                "height": item.get("coverr:height", 1080),
                "source": "coverr",
            })

            if len(videos) >= count:
                break

        log.info(f"Coverr: {len(videos)} clips for '{query}'")
        return videos

    except Exception as e:
        log.warning(f"Coverr search failed for '{query}': {e}")
        return []


def download_coverr_clip(url: str, filename: str) -> str:
    """Download a Coverr video clip to output directory."""
    output_path = str(OUTPUT_DIR / filename)
    try:
        resp = requests.get(
            url, stream=True, timeout=60,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        resp.raise_for_status()
        with open(output_path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
        log.info(f"Coverr clip saved: {filename}")
        return output_path
    except Exception as e:
        log.warning(f"Coverr download failed ({filename}): {e}")
        return ""


# ─────────────────────────────────────────────────────────────────────────────
# Main entry point — called by footage_fetcher.fetch_satisfying_footage()
# ─────────────────────────────────────────────────────────────────────────────

def fetch_satisfying_clips_for_niche(
    niche_name: str,
    count: int = 5,
    script_keywords: List[str] = None,
) -> List[str]:
    """
    Fetch visually satisfying, loopable clips best suited for the given niche.

    Strategy:
      1. If COVERR_API_KEY is set → try Coverr with niche-specific terms
      2. Return Coverr paths (Pexels fallback handled by footage_fetcher)

    The Pexels satisfying fallback is intentionally NOT done here —
    it's handled in footage_fetcher.fetch_satisfying_footage() so
    the niche-specific Pexels term lists in this module can still be used.

    Returns:
        List of local file paths to downloaded Coverr clips.
        Empty list if Coverr is not configured (Pexels fallback kicks in).
    """
    if not _coverr_available():
        log.info("Coverr not configured — Pexels satisfying mode will handle footage")
        return []

    # Build ordered search queue
    niche_terms = NICHE_SATISFYING_MAP.get(niche_name, []).copy()
    random.shuffle(niche_terms)

    # Prepend script keywords as hints (visual ones only)
    if script_keywords:
        visual_kws = [
            kw for kw in script_keywords
            if 2 <= len(kw.split()) <= 4 and len(kw) < 30
        ]
        niche_terms = visual_kws[:2] + niche_terms

    downloaded = []

    for query in niche_terms:
        if len(downloaded) >= count:
            break
        videos = search_coverr(query, count=count - len(downloaded))
        for j, video in enumerate(videos):
            if len(downloaded) >= count:
                break
            filename = f"sat_{len(downloaded)}_{j}.mp4"
            path = download_coverr_clip(video["url"], filename)
            if path:
                downloaded.append(path)
        time.sleep(0.3)

    log.info(
        f"Coverr satisfying fetch: {len(downloaded)}/{count} clips for '{niche_name}'"
    )
    return downloaded


def get_satisfying_pexels_terms(niche_name: str, script_keywords: List[str] = None) -> List[str]:
    """
    Return curated Pexels search terms for satisfying/loopable footage.
    Used by footage_fetcher as the Pexels fallback vocabulary.

    Returns an ordered list from most to least niche-specific.
    """
    niche_terms = NICHE_SATISFYING_MAP.get(niche_name, []).copy()

    # Mix in visual script keywords
    if script_keywords:
        visual_kws = [
            kw for kw in script_keywords
            if 2 <= len(kw.split()) <= 4 and len(kw) < 30
        ]
        niche_terms = visual_kws[:2] + niche_terms

    # Pad with global pool
    pool = [t for t in SATISFYING_POOL_PEXELS if t not in niche_terms]
    random.shuffle(pool)
    return niche_terms + pool


if __name__ == "__main__":
    # Quick test — set COVERR_API_KEY in .env first to test Coverr path
    key_status = "SET" if _coverr_available() else "NOT SET (Pexels fallback will be used)"
    print(f"Coverr API key: {key_status}")
    terms = get_satisfying_pexels_terms("Hidden Places & Mysteries")
    print(f"Pexels terms for mystery niche: {terms[:6]}")

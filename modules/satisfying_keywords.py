"""
Satisfying Footage Keyword Library
Curated Pexels search terms optimised for ASMR/loopable visual quality.

These terms are NOT chosen to match the script topic.
They are chosen because the footage looks hypnotic and satisfying —
flowing water, fire, bokeh, fog, ocean waves, etc.

Why this works:
  YouTube Shorts viewers swipe away when footage looks generic or
  mismatched. Visually satisfying B-roll holds attention regardless
  of topic, lifting completion rate and watch-time signals.

Each niche gets its own list tuned to the emotional tone of the content:
  - Mystery/hidden places  → dark, atmospheric, ancient-feeling
  - Finance/billionaire    → luxury, sleek, contemplative
  - AI/tech               → abstract, light-based, futuristic-feeling
  - etc.
"""

import random
from typing import List, Optional

# ── Per-niche satisfying search terms ─────────────────────────────────────────
# Ordered from most to least niche-appropriate.
# Pexels works best with 2-4 word concrete visual phrases.
# ─────────────────────────────────────────────────────────────────────────────
NICHE_SATISFYING_MAP = {
    "Psychology of Money": [
        "luxury office dark",
        "counting cash machine",
        "ticking wall clock",
        "brain silhouette light",
        "digital currency graph",
        "pen writing check",
        "investing stock chart",
        "coffee pour slow",
        "rain glass window",
        "bokeh city lights",
    ],
    "Billionaire Case Studies": [
        "city skyline night",
        "private jet landing",
        "luxury yacht sea",
        "corporate boardroom glass",
        "signing document pen",
        "gold bar stack",
        "businessman suit walk",
        "smoke whiskey dark",
        "ocean waves sunset",
        "clouds sunset time",
    ],
    "Financial Mistakes": [
        "cutting credit card",
        "empty wallet leather",
        "coin drop jar",
        "calculator hand typing",
        "broken piggy bank",
        "rain glass window",
        "hourglass sand running",
        "shredding paper machine",
        "shopping cart empty",
        "sad man silhouette",
    ],
}

# Global pool — used when niche list is exhausted or niche is unknown.
# These are universally satisfying and work for any content.
GLOBAL_SATISFYING_POOL = [
    "ocean waves slow motion",
    "rain drops macro close",
    "flowing river water calm",
    "waterfall mist nature",
    "fire flames dark background",
    "sand dunes golden sunset",
    "fog forest morning light",
    "clouds timelapse sunset",
    "snow falling slow motion",
    "lightning storm dark sky",
    "coffee pour close up",
    "smoke swirl slow motion",
    "bokeh light blur soft",
    "city lights night rain",
    "lava flowing volcanic slow",
    "aurora borealis night sky",
    "waves crashing rocks",
    "river stream peaceful",
    "campfire flames close",
    "rain puddle ripple",
]


def get_satisfying_pexels_terms(
    niche_name: str,
    script_keywords: List[str] = None,
) -> List[str]:
    """
    Return an ordered list of Pexels search terms for satisfying/loopable footage.

    Priority:
      1. Script-derived visual keywords (if short and concrete)
      2. Niche-specific curated satisfying terms
      3. Global satisfying pool (shuffled for variety)

    Args:
        niche_name:      Content niche (used to select themed satisfying terms)
        script_keywords: AI-generated keywords from the script (used as hints)

    Returns:
        Ordered list of Pexels search query strings, from best to last resort.
    """
    # 1. Start with niche terms (already in priority order)
    niche_terms = NICHE_SATISFYING_MAP.get(niche_name, []).copy()

    # 2. Prepend any script keywords that look visual and concrete
    if script_keywords:
        visual_kws = [
            kw.strip() for kw in script_keywords
            if 2 <= len(kw.strip().split()) <= 4 and len(kw.strip()) < 35
        ]
        # Only use the first 2 to avoid making footage too literal
        niche_terms = visual_kws[:2] + niche_terms

    # 3. Pad with global pool (shuffled for variety across runs)
    pool_extras = [t for t in GLOBAL_SATISFYING_POOL if t not in niche_terms]
    random.shuffle(pool_extras)
    full_list = niche_terms + pool_extras

    return full_list

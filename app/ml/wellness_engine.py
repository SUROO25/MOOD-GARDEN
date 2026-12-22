"""Transparent, rule-based wellness scoring. All scores are 0-100. Not a diagnosis."""

EMOJI_SCORES = {"😀": 90, "😄": 90, "😊": 85, "🙂": 75, "😌": 75, "😐": 55, "😕": 40,
                "😔": 30, "😢": 20, "😰": 20, "😫": 15, "😡": 20, "😴": 45}
POSITIVE = ("good", "great", "happy", "calm", "relaxed", "excited", "fine", "better", "hopeful", "proud", "rested")
NEGATIVE = ("sad", "stress", "anxious", "tired", "angry", "lonely", "bad", "worried", "exhausted",
            "overwhelmed", "depress", "hopeless", "upset", "scared")
WEIGHTS = {"mood": 0.45, "sleep": 0.25, "activity": 0.15, "screen": 0.15}

SUGGESTIONS = {
    "sleep_score": ("Low sleep score", "Sleep hygiene",
                    ["Aim for 7 to 9 hours of sleep", "Keep a regular bedtime", "Put screens away 30 minutes before bed"]),
    "screen_score": ("High screen time", "Digital detox",
                     ["Take a 5 minute break every hour", "Keep one meal a day screen free"]),
    "activity_score": ("Low activity", "Movement",
                       ["Take a 20 minute walk", "Stretch between study sessions"]),
    "mood_score": ("Low mood", "Stress management",
                   ["Try slow breathing for 5 minutes", "Talk to someone you trust", "Write down what is on your mind"]),
}


def _clamp(value):
    return round(max(0.0, min(100.0, value)), 1)


def score_emoji_mood(emoji):
    return float(EMOJI_SCORES.get(emoji, 55))


def score_text_mood(text):
    words = (text or "").lower()
    positive = sum(word in words for word in POSITIVE)
    negative = sum(word in words for word in NEGATIVE)
    return _clamp(55 + 12 * positive - 12 * negative)


def compute_wellness(mood_score, sleep_hours=None, screen_hours=None, activity_minutes=None):
    """Missing inputs count as a neutral 60."""
    sleep = 60.0 if sleep_hours is None else _clamp(100 - abs(8 - sleep_hours) * 18)
    screen = 60.0 if screen_hours is None else _clamp(100 - max(0, screen_hours - 2) * 12)
    activity = 60.0 if activity_minutes is None else _clamp(activity_minutes / 30 * 100)
    wellness = _clamp(mood_score * WEIGHTS["mood"] + sleep * WEIGHTS["sleep"]
                      + activity * WEIGHTS["activity"] + screen * WEIGHTS["screen"])
    stress = _clamp(100 - wellness)
    category = "Low" if stress < 30 else "Moderate" if stress < 55 else "High" if stress < 75 else "Severe"
    return {"wellness_score": wellness, "stress_level": stress, "sleep_score": sleep,
            "screen_score": screen, "activity_score": activity, "mood_score": _clamp(mood_score),
            "category": category}


def mood_trend(scores):
    """scores: mood scores, oldest first."""
    if len(scores) < 4:
        return "Stable"
    recent = scores[-7:]
    half = len(recent) // 2
    change = sum(recent[half:]) / len(recent[half:]) - sum(recent[:half]) / half
    return "Improving" if change > 7 else "Declining" if change < -7 else "Stable"


def recommendations(scores):
    result = [{"trigger": trigger, "category": category, "suggestions": items}
              for key, (trigger, category, items) in SUGGESTIONS.items()
              if (scores.get(key) or 0) < 60]
    return result or [{"trigger": "Doing well", "category": "Keep it up",
                       "suggestions": ["Keep your current routine", "Check in again tomorrow"]}]

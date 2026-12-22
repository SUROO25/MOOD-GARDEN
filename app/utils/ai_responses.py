"""Keyword-based supportive replies. Not an AI model and not medical advice."""
import re

CRISIS_PATTERN = re.compile(
    r"suicid|kill(ing)? my ?self|end(ing)? my life|want(ed)? to die|wanna die|self[- ]?harm|"
    r"hurt(ing)? my ?self|cut(ting)? my ?self|no reason to live|better off dead|don'?t want to (live|be alive)",
    re.IGNORECASE,
)

CRISIS_MESSAGE = (
    "I'm really sorry you're feeling this much pain. You deserve help from a person right now. "
    "In India, call Tele-MANAS on 14416 (free, 24 hours), or 112 if you are in immediate danger. "
    "In the US, call or text 988. Please also tell someone you trust and ask them to stay with you."
)

REPLIES = (
    (("stress", "overwhelm", "pressure", "exam"),
     "That sounds like a lot of pressure. Try breathing in for 4 counts and out for 6, a few times. What feels most urgent?"),
    (("anxious", "anxiety", "worried", "nervous", "scared"),
     "Feeling anxious is hard. Name five things you can see around you. What is worrying you most?"),
    (("sad", "lonely", "alone", "cry", "upset"),
     "I'm sorry you're feeling low. Is there someone you could message today, even just to say hello?"),
    (("sleep", "tired", "insomnia", "exhausted"),
     "Rest matters a lot. A fixed bedtime and less screen time before sleep may help. How have your nights been?"),
    (("angry", "frustrated", "annoyed"),
     "That sounds frustrating. A short walk can give you some space. What happened?"),
    (("happy", "good", "great", "excited"),
     "I'm glad to hear that. What helped make today feel good?"),
)


def is_crisis(text):
    return bool(CRISIS_PATTERN.search((text or "").replace("\u2019", "'")))


def generate_reply(text):
    if is_crisis(text):
        return CRISIS_MESSAGE
    lowered = text.lower()
    for keywords, reply in REPLIES:
        if any(word in lowered for word in keywords):
            return reply
    return "Thank you for sharing. Can you tell me a bit more about how that feels?"

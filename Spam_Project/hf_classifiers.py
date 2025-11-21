import re

# Simple keyword-based threat detector
def check_threat(text):
    threat_keywords = [
        "kill", "shoot", "murder", "attack",
        "bomb", "stab", "burn you", "destroy you",
        "beat you", "hurt you"
    ]
    text_l = text.lower()
    return any(word in text_l for word in threat_keywords)

# Simple toxicity / abusive detector
def check_toxicity(text):
    abusive_words = [
        "idiot", "stupid", "fuck", "shit",
        "bastard", "moron", "asshole",
        "dumb", "fool"
    ]
    text_l = text.lower()
    return any(word in text_l for word in abusive_words)

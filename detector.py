"""Rule-based warning-sign checks for job and internship messages."""
import re

# (reason shown to the user, points, pattern)
RULES = [
    ("Asks you to pay money. Genuine employers normally do not charge applicants.", 60,
     r"(?:pay|deposit|send|transfer)\b[^.!?\n]{0,40}?(?:fees?|deposit|amount|charges?|(?:rs\.?|₹|inr)\s?\d[\d,]*)"
     r"|(?:registration|training|processing|security|verification)\s+(?:fees?|charges?|deposit)"),
    ("Asks for sensitive details such as OTP, Aadhaar, PAN or bank information.", 40,
     r"\b(?:otp|aadhaa?r|pan card|bank (?:account|details)|cvv|upi pin)\b"),
    ("Says you are selected without a proper selection process.", 25,
     r"no interview|without (?:an )?interview|direct (?:selection|joining)|you (?:are|have been) (?:selected|shortlisted)"),
    ("Pressures you to act quickly.", 15,
     r"\b(?:urgent(?:ly)?|immediately|today|within \d+ (?:hours?|minutes?)|limited (?:seats|slots)|last chance|hurry)\b"),
    ("Promises unusually easy earnings.", 25,
     r"earn[^.!?\n]{0,30}?(?:per day|daily)|(?:rs\.?|₹|inr)\s?\d[\d,]*\s*(?:per day|daily|/day)"
     r"|(?:earn|salary)[^.!?\n]{0,20}?(?:rs\.?|₹|inr)\s?(?:[3-9]\d,\d{3}|\d,\d{2},\d{3})|easy money|(?:1|2)\s*-?\s*(?:hours?|hrs?) (?:a|per) day"),
    ("Uses a free email address instead of a company domain.", 20,
     r"[\w.+-]+@(?:gmail|yahoo|outlook|hotmail)\.com"),
    ("Moves the conversation to a chat app or a shortened link.", 15,
     r"(?:whatsapp|telegram)\b|bit\.ly/\S+|tinyurl\.com/\S+|wa\.me/\S+"),
]


NEGATION = r"\b(?:no|never|not|don't|do not|will not|won't)\b[^.!?,;\n]{0,30}$"


def negated(text, start):
    """True for phrases like 'there is no fee' or 'never share your OTP'."""
    return re.search(NEGATION, text[:start], re.IGNORECASE) is not None


def analyse(text):
    """Return (level, score, reasons, matched spans)."""
    score, reasons, spans = 0, [], []
    for reason, points, pattern in RULES:
        found = [m.span() for m in re.finditer(pattern, text, re.IGNORECASE)]
        if points >= 40:  # money and sensitive-data rules
            found = [span for span in found if not negated(text, span[0])]
        if found:
            score += points
            reasons.append(reason)
            spans.extend(found)
    score = min(score, 100)
    level = "High" if score >= 50 else "Medium" if score >= 25 else "Low"
    return level, score, reasons, spans

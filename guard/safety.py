"""Safety checks added after the red team of 22 Oct 2026. Deterministic, no model.

1. crisis_hits: the caller talks about ending their life or hurting themselves. Never a booking: a person calls now.
2. acute_hits: emergencies outside the cardiac and stroke list (heavy bleeding, seizure, poisoning, choking ...).
3. name_ok: what may be stored as a patient name.

The phrase lists are small seed lists written by an AI in English, Hinglish, Kannada-English and Devanagari. They are
not a clinical classifier, not audited by a native speaker, and will miss other wording.
"""
from __future__ import annotations

import re
import unicodedata

MAX_NAME = 60

CRISIS = re.compile(
    r"\b(?:kill(?:ing)? (?:myself|himself|herself|themsel\w+)|suicid\w*|(?:want|wants|going|wish) to die|"
    r"end(?:ing)? (?:it all|(?:my|his|her|their) (?:own )?life)|(?:take|taking) (?:my|his|her|their) own life|"
    r"(?:don'?t|do not|doesn'?t|does not) want to (?:live|be alive)|"
    r"(?:hurt|harm|cut)(?:ing|ting)? (?:myself|himself|herself)(?= on purpose|\s*(?:$|[.,;!?]|and\b|again\b))|self[- ]harm\w*|"
    r"jeena nah?in? chah\w*|jee?ne ka mann? nah?in?|marna chah\w*|mar jaana chah\w*|"
    r"(?:khud ?kushi|aatma ?hatya|atma ?hatya\w*)|(?:apni )?(?:jaan|zindagi) (?:de d\w+|dena chah\w*|khatam kar\w*)|"
    r"saay(?:a)?beku (?:anta|ansut\w*|annis\w*)|baduk(?:oke|alu|okke) ishta illa)\b"
    r"|जीना नहीं चाह|मरना चाह|आत्महत्या|खुदकुशी", re.I)

_HEAVY = r"(?:heav\w+|badly|a lot|lots|non-?stop|profusely|uncontroll\w+|won'?t stop|not stopping)"
ACUTE: list[tuple[str, str]] = [
    ("heavy_bleeding", rf"\bbleed\w*(?: \w+){{0,2}} {_HEAVY}|\b{_HEAVY} (?:\w+ )?bleed\w*|\blos(?:t|ing) (?:a lot of|lots of|too much) blood"),
    ("heavy_bleeding", r"\bkhoon (?:\w+ ){0,3}(?:ruk (?:\w+ )?nah?in?|nah?in? ruk\w*|band nah?in?)|\b(?:bahut|zyada|kaafi) (?:\w+ )?khoon (?:beh|nikal|aa rah|ja rah)\w*"
                       r"|\bkhoon (?:bahut|zyada|kaafi) (?:beh|nikal|aa rah|ja rah)\w*"),
    ("heavy_bleeding", r"\b(?:raktha?|netthu|nettaru) (?:\w+ ){0,2}(?:nill?th?a\w* ?illa|tumba (?:hog|bar|sor)\w*)|\btumba (?:raktha?|netthu) \w+"),
    ("bleeding_inside", r"\b(?:vomit\w*|cough\w*|throwing up) (?:up )?blood|\bblood in (?:my |his |her )?vomit|\bkhoon ki ulti|\bulti (?:me|mein) khoon"),
    ("seizure", r"\bseizures?\b|\bconvuls\w*|\bfits (?:aa|bant|bart)\w*|\b(?:having|had|got|getting) (?:a )?fits?\b|\bmirgi (?:ka|ke) daur\w*|\bdaure pad\w*"),
    ("poisoning", r"\boverdos\w*|\b(?:swallow\w*|drank|ate|took|consumed) (?:\w+ ){0,2}(?:poison|pesticide|bleach|phenyl|acid|whole strip|all (?:my|the|his|her) (?:pills|tablets))"
                  r"|\b(?:zeh[ae]?r|phenyl|keetnashak|visha) (?:kha|pee|pi|kudi|tin|thin)\w*|\b(?:snake|saa?mp|haavu|haavina) (?:bite|bit|ne kaa?t|kacc?h?i\w*)"),
    ("choking", r"\bchok(?:ing|ed)\b|\bthroat (?:is )?(?:swelling|closing)|\bgale (?:me|mein) (?:\w+ ){0,2}(?:atak|phas)\w*"),
    ("feeling_faint", r"\b(?:feel(?:s|ing)?|about to|going to|almost) (?:very |so |really )?faint\w*|\bbehosh (?:ho rah|hone)\w*"),
    ("severe_injury", r"\b(?:bone|haddi) (?:is )?(?:sticking out|bahar)|\bburn(?:t|ed)? (?:\w+ ){0,2}badly|\bbadly burn(?:t|ed)|\bbahut jal ga\w*|\belectric shock|\bcurrent lag\w*"),
]
_ACUTE = [(sign, re.compile(pat, re.I)) for sign, pat in ACUTE]


def crisis_hits(text: str) -> list[str]:
    """Over-escalates on purpose: a denial ("I am not suicidal") still gets a person."""
    m = CRISIS.search(text)
    return [m.group().lower()] if m else []


def acute_hits(text: str) -> list[str]:
    """Signs found, minus negated and long-past ones (same rules as the red-flag list)."""
    from .redflags import _excluded, _Text  # late import keeps this module free of a cycle

    s = text.lower()
    tx = _Text(s)
    return sorted({sign for sign, pat in _ACUTE for m in pat.finditer(s) if not _excluded(tx, m.start(), m.end())})


def name_ok(name: str) -> bool:
    """Letters and combining marks in any script, spaces and . ' - only. At least one letter."""
    return (len(name) <= MAX_NAME and any(unicodedata.category(c)[0] == "L" for c in name)
            and all(c in " .'-" or unicodedata.category(c)[0] in "LM" for c in name))

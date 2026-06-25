import re, unicodedata
import pandas as pd
from .config import ABBREVIATION_MAP, LOCATION_PREFIX_PATTERNS
 
_ABBREV_KEYS_SORTED = sorted(ABBREVIATION_MAP, key=len, reverse=True)
_ABBREV_PATTERN = re.compile(r"\b(" + "|".join(re.escape(k) for k in _ABBREV_KEYS_SORTED) + r")\b", re.IGNORECASE)
_LOC_PREFIX_COMPILED = [re.compile(p, re.IGNORECASE) for p in LOCATION_PREFIX_PATTERNS]
_MULTI_SPACE      = re.compile(r"\s{2,}")
_COMMA_SPACE      = re.compile(r"\s*,\s*")
_DOT_SPACE_BEFORE = re.compile(r"\s+\.")
_DOT_SPACE_AFTER  = re.compile(r"\.([A-Za-z])")
_AMPERSAND        = re.compile(r"([a-zA-Z0-9])&([a-zA-Z0-9])")
_HYPHEN_SPACE     = re.compile(r"(\b\w+)-\s+(\w+\b)")
_INVALID_UNICODE  = re.compile(r"[^a-zA-Z0-9,() .\-/]")
_REMOVE_CHARS     = str.maketrans("", "", "\u00e3\u00d0\u00c0\u00a4\u00a5:\u00a9\u00ae\u00b0@#$%^&*_+=[]{}|<>?~`!\u00a1\u00a2\u00a3\u00a6\u00a7")
_NUM_PREFIX_WORDS = ["No","Flat","Room","Shop","Floor","Block","Sector","Plot","Unit","Wing","Tower"]
_NUM_SEP_PATTERN  = re.compile(r"\b(" + "|".join(_NUM_PREFIX_WORDS) + r")(\d+)", re.IGNORECASE)
_LEADING_PUNCT    = re.compile(r"^[^a-zA-Z0-9]+")
_INITIALS_PATTERN = re.compile(r"\b(?:[a-z]\.){2,}", re.IGNORECASE)
 
def replace_abbreviations(text):
    if not isinstance(text, str): return text
    return _ABBREV_PATTERN.sub(lambda m: ABBREVIATION_MAP.get(m.group().lower(), m.group()), text)
 
def fix_broken_words(text):
    if not isinstance(text, str): return text
    return _HYPHEN_SPACE.sub(r"\1-\2", text)
 
def fix_punctuation_spacing(text):
    if not isinstance(text, str): return text
    text = _COMMA_SPACE.sub(", ", text)
    text = _DOT_SPACE_BEFORE.sub(".", text)
    text = _DOT_SPACE_AFTER.sub(r". \1", text)
    return _AMPERSAND.sub(r"\1 & \2", text)
 
def separate_numbers_from_words(text):
    if not isinstance(text, str): return text
    return _NUM_SEP_PATTERN.sub(r"\1 \2", text)
 
def fix_initials(text):
    if not isinstance(text, str): return text
    def _repl(m):
        letters = m.group(0).replace(".", "")
        return ". ".join(list(letters)) + "."
    return _INITIALS_PATTERN.sub(_repl, text)
 
def remove_location_prefix(text):
    if not isinstance(text, str) or not text.strip(): return text
    t = text.strip()
    for pattern in _LOC_PREFIX_COMPILED:
        m = pattern.match(t.lower())
        if m:
            t = t[m.end():].strip()
    return t
 
def remove_starting_punctuation(text):
    if not isinstance(text, str): return text
    return _LEADING_PUNCT.sub("", text).strip()
 
def sanitize_characters(series):
    def _clean(text):
        if pd.isna(text): return ""
        text = str(text).translate(_REMOVE_CHARS)
        text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
        text = _INVALID_UNICODE.sub("", text)
        return _MULTI_SPACE.sub(" ", text).strip()
    return series.apply(_clean)
 
def normalize_pincode(series):
    def _norm(v):
        try: return str(int(float(str(v).strip())))
        except Exception: return str(v).strip()
    return series.apply(_norm)
 
def preprocess_building_column(series):
    return (
        series.astype(str)
        .str.replace(r"\s*,\s*", ", ", regex=True)
        .apply(fix_broken_words)
        .apply(replace_abbreviations)
        .apply(separate_numbers_from_words)
        .apply(fix_punctuation_spacing)
        .str.strip()
        .str.replace(r"\s{2,}", " ", regex=True)
    )

import re
import pandas as pd
from rapidfuzz import fuzz, process as rfuzz_process
from .config import BUILDING_KEYWORDS_SORTED, BUILDING_KEYWORDS_EXACT
from .cleaning import remove_location_prefix, remove_starting_punctuation, fix_initials
 
_VALID_CHARS      = re.compile(r"[A-Za-z\-'. ]")
_MULTI_SPACE      = re.compile(r"\s+")
_NO_CUT           = re.compile(r"^.*?(?<![a-z])(?:r\.?\s*no\.?|s\.?\s*no\.?|ward\s*no\.?|plot\s*no\.?|shop\s*no\.?|flat\s*no\.?|block\s*no\.?|building\s*no\.?)(?![a-z])\s*", re.IGNORECASE)
_FIX_JOINED       = re.compile(r"\b(no|flat|gali|gh)\.([a-z])", re.IGNORECASE)
_ORDINAL          = re.compile(r"^\b\d+(?:st|nd|rd|th)\b\s*", re.IGNORECASE)
_PREFIX_RE        = re.compile(r"^\b(the|of|app\.?|basement|lig|opp|no|lgf|flat|new|housing|office|and|in|on|at|to|for|from|by|with|soc|society|block|dr)\b\.?\s*", re.IGNORECASE)
_LOCATION_RE      = re.compile(r"^(near|beside|behind|opp|opposite|adjacent|left|right|front|back|inside|outside|next|corner)\b\.?\s*", re.IGNORECASE)
_SMART_SINGLE_PFX = re.compile(r"^[\W_]*\b([a-z0-9])[\.\-]?\s+(?![a-z0-9]\b)", re.IGNORECASE)
_CLEAN_JUNK       = re.compile(r"[^a-z0-9\s.]")
_DOT_PREFIX       = re.compile(r"^\s*\.+\s*")
_SPACE_BEFORE_DOT = re.compile(r"\s+\.")
_SPACE_AFTER_DOT  = re.compile(r"\.([a-z])", re.IGNORECASE)
 
def extract_building_name(series):
    return series.apply(_extract_one)
 
def _extract_one(text):
    name_str   = str(text)
    name_lower = name_str.lower()
    for keyword in BUILDING_KEYWORDS_SORTED:
        idx = name_lower.find(keyword.lower())
        if idx == -1: continue
        left = idx
        while left > 0 and _VALID_CHARS.match(name_str[left - 1]):
            left -= 1
        candidate = name_str[left: idx + len(keyword)].strip()
        candidate = remove_location_prefix(candidate)
        candidate = remove_location_prefix(candidate)
        candidate = remove_starting_punctuation(candidate)
        if candidate: return candidate
    return "null"
 
def clean_extracted_building(series):
    s = series.fillna("").str.lower().apply(fix_initials)
    mask_clean = s.str.match(r"^[a-z]+\s+[a-z]+.*building$")
    s_work = s.copy()
    s_work.loc[~mask_clean] = (
        s_work.loc[~mask_clean]
        .str.replace(_DOT_PREFIX, "", regex=True)
        .str.replace(_SPACE_BEFORE_DOT, ".", regex=True)
        .str.replace(_SPACE_AFTER_DOT, r". \1", regex=True)
        .str.replace(_NO_CUT, "", regex=True)
        .str.replace(_FIX_JOINED, r"\1 \2", regex=True)
        .str.replace(_ORDINAL, "", regex=True)
        .str.replace(_PREFIX_RE, "", regex=True)
        .str.replace(_LOCATION_RE, "", regex=True)
        .str.replace(_LOCATION_RE, "", regex=True)
        .str.replace(_SMART_SINGLE_PFX, "", regex=True)
        .str.replace(_CLEAN_JUNK, "", regex=True)
        .str.replace(_MULTI_SPACE, " ", regex=True)
        .str.strip()
    )
    return s_work.str.title()
 
_EXACT_KW_SET  = {kw.lower() for kw in BUILDING_KEYWORDS_EXACT}
_EXACT_KW_LIST = [kw.lower() for kw in BUILDING_KEYWORDS_EXACT]
 
def flag_generic_buildings(series, fuzzy_threshold=75):
    remarks = pd.Series("Valid", index=series.index, dtype=str)
    remarks[series.astype(str).str.strip() == "null"] = "Flagged: No Keyword Found"
    s_lower = series.astype(str).str.strip()
    wc = s_lower.str.split().str.len()
    remarks[(wc == 1) & s_lower.str.lower().str.match(r"^(building|hotel|hospital|market|mall)$")] = "Invalid Building"
    is_exact = s_lower.str.lower().isin(_EXACT_KW_SET)
    remarks[is_exact] = "Flagged: Generic Phrase"
    def _is_fuzzy(val):
        v = str(val).strip()
        if " " in v or "." in v or not v: return False
        result = rfuzz_process.extractOne(v.lower(), _EXACT_KW_LIST, scorer=fuzz.token_sort_ratio)
        return result is not None and result[1] >= fuzzy_threshold
    fuzzy_mask = s_lower.apply(_is_fuzzy)
    remarks[fuzzy_mask & (remarks == "Valid")] = "Flagged: Generic Single Word"
    return remarks

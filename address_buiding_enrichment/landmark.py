import re
import pandas as pd
from .config import (LANDMARK_STOP_KEYWORDS, LANDMARK_T1_TRIGGERS,
    LANDMARK_T2_ENTITIES, LANDMARK_T3_ENTITIES, LANDMARK_T4_ENTITIES,
    LANDMARK_T5_TRIGGERS, STREET_PRIORITY)
 
_EXPAND = [
    (re.compile(r"(?i)\bopp[\.:]?\b"), "Opposite "),
    (re.compile(r"(?i)\bnr[\.:]?\b"),  "Near "),
    (re.compile(r"(?i)\bb/h\b"),        "Behind "),
    (re.compile(r"(?i)\bhsptl\b"),      "Hospital "),
    (re.compile(r"(?i)\bSch(?:oo)?\b"), "School "),
]
_STOP_SORTED = sorted(LANDMARK_STOP_KEYWORDS, key=len, reverse=True)
_LANDMARK_PATTERNS = {
    1: re.compile(r"((?:" + "|".join(LANDMARK_T1_TRIGGERS) + r")\s+[^,(]+)", re.IGNORECASE),
    2: re.compile(r"([^,]*\b(?:" + "|".join(LANDMARK_T2_ENTITIES) + r")\b[^,(]*)", re.IGNORECASE),
    3: re.compile(r"([^,]*\b(?:" + "|".join(LANDMARK_T3_ENTITIES) + r")\b[^,(]*)", re.IGNORECASE),
    4: re.compile(r"([^,]*\b(?:" + "|".join(LANDMARK_T4_ENTITIES) + r")\b[^,(]*)", re.IGNORECASE),
    5: re.compile(r"((?:" + "|".join(LANDMARK_T5_TRIGGERS) + r")\s+[^,(]+)", re.IGNORECASE),
}
_STRIP_KW  = ["Nagar","Colony","Vihar","Extension","Layout","Township","Sector","Block","Phase"]
_STRIP_PAT = re.compile(r"\b(?:" + "|".join(re.escape(k) for k in sorted(_STRIP_KW, key=len, reverse=True)) + r")\b", re.IGNORECASE)
_AREA_KEYWORDS = {"colony","gali","naka","path","nagar","vihar","peth","bazaar","market"}
_STREET_NOISE  = re.compile(r"\b(?:building|door|plot|room|shop|flat|survey|sr|c/o|no\.?|tc|dno)\s*[\.:/]?\s*\d+[\\/\-\w]*|\b\d+[\\/\-\.]\d+[a-z]?\b|\b[a-z]{1,3}[\\/\-]\d+[a-z]?\b", re.IGNORECASE)
_ST_STRIP_KW   = ["Gali","Nagar","Circle","Rasta","Street","Main","Extension","Colony","Vihar","Square","Marg","Link","Ext","Naka","Peth","Road","Rd","Bypass","Path","Bazaar","Lane","Chowk","Market"]
_ST_STRIP_PAT  = re.compile(r"\b(?:" + "|".join(re.escape(k) for k in sorted(_ST_STRIP_KW, key=len, reverse=True)) + r")\b", re.IGNORECASE)
 
def _expand_abbrevs(text):
    for pat, repl in _EXPAND: text = pat.sub(repl, text)
    return text
 
def _trim_to_stop(text):
    for kw in _STOP_SORTED:
        m = re.search(rf"\b{re.escape(kw)}\b", text, re.IGNORECASE)
        if m: return text[:m.end()]
    return text
 
def extract_landmark(series):
    return series.apply(_extract_landmark_one)
 
def _extract_landmark_one(text):
    if text is None or pd.isna(text) or not str(text).strip(): return ("", "Blank Input")
    text  = _expand_abbrevs(str(text))
    found = []
    for priority, pattern in _LANDMARK_PATTERNS.items():
        for m in pattern.findall(text):
            extracted = (m if isinstance(m, str) else m[0]).strip()
            extracted = re.sub(r"[^\w\s]+$", "", extracted)
            extracted = re.sub(r"\s+", " ", extracted).strip()
            extracted = _trim_to_stop(extracted)
            if len(extracted.split()) > 1:
                found.append({"text": extracted, "priority": priority})
    if not found: return ("", "Flagged: No Valid Landmark")
    best = min(found, key=lambda x: (x["priority"], -len(x["text"].split())))
    return (best["text"], "Valid Landmark")
 
def clean_landmark_column(series):
    # FIX-17: return "" instead of original NaN value
    def _clean(text):
        if pd.isna(text) or not isinstance(text, str): return ""
        cleaned = _STRIP_PAT.sub("", text)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        return re.sub(r"^[\s,]+|[\s,]+$", "", cleaned)
    return series.apply(_clean)
 
def extract_street(series):
    return series.apply(_extract_street_one)
 
def _extract_street_one(address_string):
    if address_string is None or pd.isna(address_string): return ""
    text = _STREET_NOISE.sub(" | ", str(address_string).lower())
    segments = [seg.strip() for seg in re.split(r"[,/|]", text)]
    candidates = []
    for seq_num, segment in enumerate(segments):
        segment = re.sub(r"^[^\w\s]+|[^\w\s]+$", "", segment).strip()
        segment = re.sub(r"\s+", " ", segment)
        if not segment or len(segment) < 2: continue
        found_kws = [kw for kw in STREET_PRIORITY if re.search(rf"\b{re.escape(kw)}\b", segment)]
        if not found_kws: continue
        best_kw = min(found_kws, key=lambda k: STREET_PRIORITY[k])
        candidates.append({"phrase": _street_context(segment, best_kw), "keyword": best_kw, "priority": STREET_PRIORITY[best_kw], "seq": seq_num})
    if not candidates: return "ERROR: NO_KEYWORD_FOUND"
    best = sorted(candidates, key=lambda x: (x["priority"], x["seq"]))[0]
    if best["keyword"] in _AREA_KEYWORDS:
        alt = [c for c in candidates if c["keyword"] not in _AREA_KEYWORDS]
        if alt: best = sorted(alt, key=lambda x: (x["priority"], x["seq"]))[0]
    result = best["phrase"].title()
    for i in range(1, 100):
        for suf in ["St","Nd","Rd","Th"]: result = result.replace(f"{i}{suf}", f"{i}{suf.lower()}")
    if re.match(r"^[A-Z]{1,2}\d+\s", result): result = re.sub(r"^[A-Z]{1,2}\d+\s+", "", result)
    return result.strip()
 
def _street_context(segment, keyword):
    words = segment.split()
    kw_idx = next((i for i, w in enumerate(words) if re.search(rf"\b{re.escape(keyword)}\b", w)), None)
    if kw_idx is None: return segment
    skip = {"of","in","at","on","to","from","and","the","a","an"}
    start, end = max(0, kw_idx-2), min(len(words), kw_idx+2)
    sw = words[start:end]
    while len(sw) > 2 and sw[0].lower() in skip: sw = sw[1:]
    return " ".join(sw)
 
def clean_street_column(series):
    def _clean(text):
        if pd.isna(text) or not isinstance(text, str): return ""
        cleaned = _ST_STRIP_PAT.sub("", text)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        return re.sub(r"^[\s,]+|[\s,]+$", "", cleaned)
    return series.apply(_clean)

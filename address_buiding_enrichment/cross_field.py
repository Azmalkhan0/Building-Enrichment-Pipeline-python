import re, unicodedata
import numpy as np
import pandas as pd
 
_NUMBER_SPACE = re.compile(r"(?<=\d)\s+(?=\d)")
_LONG_NUMBER  = re.compile(r"\b\d{7,}\b")
_PLUS_TOKEN   = re.compile(r"\b\S*\+\S*\b")
_INVALID_CHARS= re.compile(r"[^a-zA-Z0-9,() ./-]")
_MULTI_SPACE  = re.compile(r"\s+")
_MULTI_COMMA  = re.compile(r",\s*,+")
 
def _norm(s):
    return s.astype(str).str.lower().str.strip().str.replace(r"[^a-z0-9 ]", "", regex=True)
 
def _find_col(df, candidates):
    for c in candidates:
        if c in df.columns: return c
    return None
 
def flag_cross_duplicates(df):
    df = df.copy().fillna("")
    bld  = _find_col(df, ["building_name_clean","given_building","Cleaned_Full_building"])
    lmk  = _find_col(df, ["landmark_clean","update_Landmark","Cleaned_Landmark"])
    area = _find_col(df, ["areaname","area"])
    city = _find_col(df, ["city"])
    if not all([bld, lmk, area, city]):
        print("[CROSS] Some columns missing — skipping cross-field check"); return df
    b, l, a, c = _norm(df[bld]), _norm(df[lmk]), _norm(df[area]), _norm(df[city])
    ne = lambda s: s != ""
    df["building_remark"] = np.select(
        [ne(b)&(b==l), ne(b)&(b==a), ne(b)&(b==c)],
        ["landmark name found","area name found","city name found"], default=""
    )
    df["landmark_remark"] = np.select(
        [ne(l)&(l==a), ne(l)&(l==c)],
        ["area name found","city name found"], default=""
    )
    df["area_remark"] = np.where(ne(a)&(a==c), "city name found", "")
    print(f"[CROSS] Building={(df['building_remark']!='').sum():,}  "
          f"Landmark={(df['landmark_remark']!='').sum():,}  "
          f"Area={(df['area_remark']!='').sum():,}")
    return df
 
def clean_full_address(series):
    return series.astype(str).apply(_clean_address_one)
 
def _clean_address_one(text):
    if not text or text == "nan": return ""
    text = _NUMBER_SPACE.sub("", text)
    text = _LONG_NUMBER.sub("", text)
    text = _PLUS_TOKEN.sub("", text)
    text = _INVALID_CHARS.sub("", text)
    text = unicodedata.normalize("NFKD", text).encode("ascii","ignore").decode("ascii")
    text = re.sub(r"\s*,\s*", ", ", text)
    text = _MULTI_COMMA.sub(",", text)
    text = re.sub(r"^,\s*", "", text)
    text = re.sub(r"\s*,+$", "", text)
    return _MULTI_SPACE.sub(" ", text).strip()
 
def add_address_remark(series):
    return series.str.count(" ").apply(lambda x: "incorrect" if x <= 2 else "correct")

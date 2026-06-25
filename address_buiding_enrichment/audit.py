import re
import gc          # FIX-11: was missing
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from .config import (CATEGORY_CHECKS, BUILDING_CONTAINER_KEYWORDS, RESIDENTIAL_KEYWORDS,
    TYPE_FLAG_1_CATEGORIES, TYPE_FLAG_2_CATEGORIES, INVALID_FIRST_WORDS,
    INVALID_EXCEPTIONS_PATTERN, MAX_DISTANCE_KM)
from .invalid_keywords import INVALID_KEYWORDS
from .cleaning import normalize_pincode
 
def _build_pattern(keywords):
    cleaned = list({kw.strip().lower() for kw in keywords if kw and kw.strip()})
    cleaned.sort(key=len, reverse=True)
    return re.compile(r"(?<![a-z0-9])(" + "|".join(re.escape(k) for k in cleaned) + r")(?![a-z0-9])", re.IGNORECASE)
 
_BUILDING_CONT = _build_pattern(BUILDING_CONTAINER_KEYWORDS)
_RESIDENTIAL   = _build_pattern(RESIDENTIAL_KEYWORDS)
_INVALID_PAT   = _build_pattern(INVALID_KEYWORDS)
_INVALID_EXC   = re.compile(INVALID_EXCEPTIONS_PATTERN, re.IGNORECASE)
_CAT_PATTERNS  = {cat: _build_pattern(kws) for cat, kws in CATEGORY_CHECKS}
_CLEAN_RE      = re.compile(r"[^a-zA-Z0-9\s.]")
_MULTI_SPACE   = re.compile(r" +")
 
# FIX-14: added "Residential Buildings" key which was missing, causing KeyError
_PRIORITY_MAP  = {
    "Cinema Halls":1, "Hotels":1, "Market":1, "Hospitals":1, "Business Centres":1,
    "Shopping Centres":2, "Schools":2, "Sports":2, "Malls":2, "Halls":2,
    "Hostels":2, "Auditorium":2,
    "Educational Institutes":3,
    "Residential Buildings":4,   # FIX-14
    "Religious Places":5, "Ashrams":5, "Parks":5,
}
 
def _vm(s, pat):  return s.str.contains(pat, regex=True)
def _clean_s(s):
    return (
        s.fillna("").str.strip()
         .str.replace(_CLEAN_RE, "", regex=True)
         .str.replace(_MULTI_SPACE, " ", regex=True)
         .str.strip()
    )
def _norm_cmp(s): return s.fillna("").str.lower().str.replace(r"[^a-z0-9]","",regex=True)
 
def sanity_no_space(s):
    return (s.str.strip()!="") & ~s.str.contains(" ",regex=False) & ~s.str.contains(r"\.",regex=False)
 
def sanity_bad_first(s):
    fw = s.str.split(" ").str[0].str.lower().str.strip()
    return (s.str.count(" ")==1) & (fw.str.match(r"^[a-z]\.?$") | fw.isin(INVALID_FIRST_WORDS))
 
def categorize_buildings(name_series):
    s = _clean_s(name_series).str.lower()
    bp = pd.Series(999, index=s.index)
    bc = pd.Series("",  index=s.index, dtype=str)
    has_bld = _vm(s, _BUILDING_CONT) | _vm(s, _RESIDENTIAL)
    for cat_name, _ in CATEGORY_CHECKS:
        cm = _vm(s, _CAT_PATTERNS[cat_name])
        p  = _PRIORITY_MAP[cat_name]
        if cat_name == "Parks":
            pp = cm & ~has_bld; mp = cm & has_bld
            btr = pp & (bp>p);  bp[btr]=p; bc[btr]="Parks"
            rp  = _PRIORITY_MAP["Residential Buildings"]
            br  = mp & (bp>rp); bp[br]=rp; bc[br]="Residential Buildings"
        else:
            bm = cm & (bp>p); bp[bm]=p; bc[bm]=cat_name
    unassigned = bc==""
    if unassigned.any():
        sub = s[unassigned]
        hb  = (_vm(sub,_BUILDING_CONT) | _vm(sub,_RESIDENTIAL)).reindex(bc.index, fill_value=False)
        bc[unassigned & hb] = "Residential Buildings"
    return bc
 
def derive_type_flag(cat):
    # FIX-TYPEFLAG: original used dtype=object and mixed "" (str) with 1/2 (int).
    # PyArrow cannot serialise a column with mixed str+int values.
    # Use nullable integer dtype "Int64": 0=unassigned, 1=residential, 2=public.
    r = pd.Series(pd.array([0] * len(cat), dtype="Int64"), index=cat.index)
    r[cat.isin(TYPE_FLAG_2_CATEGORIES)] = 2
    r[cat.isin(TYPE_FLAG_1_CATEGORIES)] = 1
    return r
 
def assign_areas_kdtree(df_b, df_a, max_dist_km=MAX_DISTANCE_KM):
    n = len(df_b)
    out_area=np.full(n,"",dtype=object); out_city=np.full(n,"",dtype=object); out_state=np.full(n,"",dtype=object)
    lat_c=[c for c in df_a.columns if "lat" in c.lower()]
    lon_c=[c for c in df_a.columns if "lon" in c.lower() or "lng" in c.lower()]
    if not lat_c or not lon_c:
        print("[AUDIT] No lat/lon in area file"); return out_area, out_city, out_state
    lc, lo = lat_c[0], lon_c[0]
    df_a = df_a.copy()
    df_a[lc] = pd.to_numeric(df_a[lc], errors="coerce")
    df_a[lo] = pd.to_numeric(df_a[lo], errors="coerce")
    df_a = df_a.dropna(subset=[lc,lo]).reset_index(drop=True)
    df_b = df_b.reset_index(drop=True).copy()
    df_b["given_lat"]  = pd.to_numeric(df_b["given_lat"],  errors="coerce")
    df_b["given_long"] = pd.to_numeric(df_b["given_long"], errors="coerce")
    for pc in df_b["given_pincode"].unique():
        bs  = df_b[df_b["given_pincode"]==pc].dropna(subset=["given_lat","given_long"])
        as_ = df_a[df_a["pincode"]==pc] if "pincode" in df_a.columns else df_a
        if bs.empty or as_.empty: continue
        tree = cKDTree(np.column_stack([np.radians(as_[lc].values), np.radians(as_[lo].values)]))
        dr, idx = tree.query(np.column_stack([np.radians(bs["given_lat"].values), np.radians(bs["given_long"].values)]), k=1)
        dk = 2*6371.0088*np.arcsin(np.clip(dr/2, 0, 1))
        aa  = as_["areaname"].values if "areaname" in as_.columns else np.full(len(as_),"")
        ac  = as_["city"].values     if "city"     in as_.columns else np.full(len(as_),"")
        ast = as_["state"].values    if "state"    in as_.columns else np.full(len(as_),"")
        for ri, d, ai in zip(bs.index, dk, idx):
            if d <= max_dist_km:
                out_area[ri]  = "" if pd.isna(aa[ai])  else str(aa[ai])
                out_city[ri]  = "" if pd.isna(ac[ai])  else str(ac[ai])
                out_state[ri] = "" if pd.isna(ast[ai]) else str(ast[ai])
    return out_area, out_city, out_state
 
def validate_pincodes(df, df_pc):
    df = df.copy()
    valid_set = set(df_pc["pincode"].unique())
    df["pincode_valid"] = df["given_pincode"].isin(valid_set)
    # FIX-15: convert each column individually; .apply(pd.to_numeric) on the
    # whole frame changes the index type and breaks .map() lookups
    pc_ref = df_pc.set_index("pincode")[["latitude","longitude","radius"]].copy()
    pc_ref["latitude"]  = pd.to_numeric(pc_ref["latitude"],  errors="coerce")
    pc_ref["longitude"] = pd.to_numeric(pc_ref["longitude"], errors="coerce")
    pc_ref["radius"]    = pd.to_numeric(pc_ref["radius"],    errors="coerce")
    df["given_lat"]  = pd.to_numeric(df["given_lat"],  errors="coerce")
    df["given_long"] = pd.to_numeric(df["given_long"], errors="coerce")
    df["_lat2"] = df["given_pincode"].map(pc_ref["latitude"])
    df["_lon2"] = df["given_pincode"].map(pc_ref["longitude"])
    df["_rad"]  = df["given_pincode"].map(pc_ref["radius"])
    with np.errstate(invalid="ignore"):
        lat1=np.radians(df["given_lat"].values.astype(float))
        lon1=np.radians(df["given_long"].values.astype(float))
        lat2=np.radians(df["_lat2"].values.astype(float))
        lon2=np.radians(df["_lon2"].values.astype(float))
        a = np.sin((lat2-lat1)/2)**2 + np.cos(lat1)*np.cos(lat2)*np.sin((lon2-lon1)/2)**2
        dist = 2*6371.0088*np.arcsin(np.sqrt(np.clip(a, 0, 1)))
    df["distance_km"]       = np.where(df["pincode_valid"], dist, np.nan)
    df["out_of_radius_flag"]= df["pincode_valid"] & df["distance_km"].notna() & (df["distance_km"] > df["_rad"].astype(float))
    return df.drop(columns=["_lat2","_lon2","_rad"])
 
def flag_area_name_match(bld, area):
    return (_norm_cmp(area)!="") & (_norm_cmp(bld)==_norm_cmp(area))
 
def _get_flag(df, col, default):
    # FIX-9: DataFrame.get() raises AttributeError on pandas>=2.0; use this helper instead.
    return df[col] if col in df.columns else pd.Series(default, index=df.index)
 
def build_audit_remarks(df, flag_inv, flag_ns, flag_bf):
    r = pd.Series("", index=df.index, dtype=object)
    r[flag_inv] += "Invalid Building; "
    r[flag_ns]  += "No Space/Dot; "
    r[flag_bf]  += "Weak First Word; "
    # FIX-9: replaced df.get(...) with safe helper
    r[_get_flag(df, "out_of_radius_flag",   False)] += "Out of Radius; "
    r[~_get_flag(df, "pincode_valid",        True)]  += "Invalid Pincode; "
    r[_get_flag(df, "area_name_found_flag", False)] += "Area==Building; "
    r = r.str.rstrip("; ")
    r[r==""] = "OK"
    return r
 
def run_audit(df, df_pincode, df_area, name_col="building_name_clean"):
    df=df.copy(); df_pincode=df_pincode.copy(); df_area=df_area.copy()
    df_pincode["pincode"] = normalize_pincode(df_pincode["pincode"])
    if "pincode" in df_area.columns:
        df_area["pincode"] = normalize_pincode(df_area["pincode"])
    print("[AUDIT] Assigning areas ...")
    oa, oc, os_ = assign_areas_kdtree(df, df_area)
    df["areaname"]=oa; df["city"]=oc; df["state"]=os_
    gc.collect()
    nc = df[name_col]
    flag_ns  = sanity_no_space(nc)
    flag_bf  = sanity_bad_first(nc)
    flag_inv = _vm(nc, _INVALID_PAT) & ~nc.fillna("").str.contains(_INVALID_EXC, regex=True)
    print(f"[AUDIT] Sanity1={flag_ns.sum():,}  Sanity2={flag_bf.sum():,}  Invalid_kw={flag_inv.sum():,}")
    df = validate_pincodes(df, df_pincode)
    df["area_name_found_flag"] = flag_area_name_match(nc, df["areaname"])
    df["building_category"]    = categorize_buildings(nc)
    df["type_flag"]            = derive_type_flag(df["building_category"])
    df["audit_remarks"]        = build_audit_remarks(df, flag_inv, flag_ns, flag_bf)
    print(f"[AUDIT] OK={(df['audit_remarks']=='OK').sum():,}  Flagged={len(df)-(df['audit_remarks']=='OK').sum():,}")
    return df

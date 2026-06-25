import time                    # FIX-12: was missing
from datetime import datetime  # FIX-12: was missing
from pathlib import Path
import pandas as pd
 
from .config      import PATHS
from .cleaning    import preprocess_building_column, sanitize_characters, normalize_pincode
from .geo         import assign_pincode
from .building    import extract_building_name, clean_extracted_building, flag_generic_buildings
from .dedup       import tag_duplicates
from .landmark    import extract_landmark, clean_landmark_column, extract_street, clean_street_column
from .cross_field import flag_cross_duplicates, clean_full_address, add_address_remark
from .audit       import run_audit
 
def _load(path):
    p = Path(path)
    if not p.exists(): raise FileNotFoundError(f"File not found: {path}")
    if p.suffix.lower()==".csv": return pd.read_csv(path, dtype=str, low_memory=False)
    return pd.read_excel(path, engine="openpyxl", dtype=str)
 
 
def _detect_col(df, candidates):
    for c in candidates:
        if c in df.columns: return c
    raise ValueError(f"None of {candidates} found. Available: {df.columns.tolist()}")
 
def _save_checkpoint(df, output_dir, step):
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    path = out / f"checkpoint_{step}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.parquet"
    df.to_parquet(path, index=False)
    print(f"    Checkpoint -> {path}")
 
def _save_final(df, output_dir):
    # FIX-3/FIX-18: output_dir is always a directory; final file is named inside it
    out  = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    path = out / f"pipeline_output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    df.to_excel(path, index=False)
    print(f"\n Final output -> {path}")
    return str(path)
 
def run_pipeline(input_path=None, pincode_geo=None, pincode_master=None,
                 area_master=None, output_dir=None, save_checkpoints=True,
                 skip_steps=None, _input_df=None):
    # FIX-7: accept pre-loaded DataFrame so chunked variant works correctly
    input_path     = input_path     or PATHS["input"]
    pincode_geo    = pincode_geo    or PATHS["pincode_geo"]
    pincode_master = pincode_master or PATHS["pincode_master"]
    area_master    = area_master    or PATHS["area_master"]
    output_dir     = output_dir     or PATHS["output_dir"]
    skip_steps     = skip_steps     or []
 
    t0 = time.time()
    print("="*60 + f"\n  PIPELINE STARTED: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n" + "="*60)
 
    if _input_df is not None:
        # FIX-7: use the pre-loaded chunk instead of re-reading from disk
        df = _input_df.copy()
        df.columns = df.columns.str.strip()
        df = df.fillna("")
        print(f"[LOAD] Using pre-loaded DataFrame: {len(df):,} rows")
    else:
        print(f"\n[LOAD] {input_path}")
        df = _load(input_path); df.columns = df.columns.str.strip(); df = df.fillna("")
        print(f"[LOAD] {len(df):,} rows x {len(df.columns)} columns")
 
    if "step0" not in skip_steps:
        print("\n-- STEP 0: Pincode spatial join ---------")
        df = assign_pincode(df, pincode_geo)
        if save_checkpoints: _save_checkpoint(df, output_dir, "step0")
    else:
        if "given_pincode" in df.columns:
            df["given_pincode"] = normalize_pincode(df["given_pincode"])
 
    if "step1" not in skip_steps:
        print("\n-- STEP 1: Building pre-cleaning --------")
        raw_col = _detect_col(df, ["GIS_building_name","building_name","raw_building"])
        df["full_building_format"] = preprocess_building_column(df[raw_col])
        print(f"[STEP1] Rows changed: {(df['full_building_format'] != df[raw_col].astype(str)).sum():,}")
        if save_checkpoints: _save_checkpoint(df, output_dir, "step1")
 
    if "step2" not in skip_steps:
        print("\n-- STEP 2: Building extraction + flagging")
        df["building_name_clean"] = extract_building_name(df["full_building_format"])
        df["building_name_clean"] = clean_extracted_building(df["building_name_clean"])
        df["building_flag"]       = flag_generic_buildings(df["building_name_clean"])
        print(f"[STEP2] Null: {(df['building_name_clean'].str.strip()=='null').sum():,}  "
              f"Flagged: {(df['building_flag']!='Valid').sum():,}")
        if save_checkpoints: _save_checkpoint(df, output_dir, "step2")
 
    if "step3" not in skip_steps:
        print("\n-- STEP 3: Phonetic deduplication -------")
        df = tag_duplicates(df, name_col="building_name_clean", pincode_col="given_pincode")
        if save_checkpoints: _save_checkpoint(df, output_dir, "step3")
 
    if "step4" not in skip_steps:
        print("\n-- STEP 4: Landmark extraction ----------")
        lmk_col = _detect_col(df, ["GIS_landmark","gis_landmark","landmark","raw_landmark"])
        results = extract_landmark(df[lmk_col])
        df["Cleaned_Landmark"] = results.map(lambda x: x[0])
        df["Landmark_Status"]  = results.map(lambda x: x[1])
        df["landmark_clean"]   = clean_landmark_column(df["Cleaned_Landmark"])
        print(f"[STEP4] Valid: {(df['Landmark_Status']=='Valid Landmark').sum():,}")
        if save_checkpoints: _save_checkpoint(df, output_dir, "step4")
 
    if "step5" not in skip_steps:
        print("\n-- STEP 5: Street extraction ------------")
        st_col = _detect_col(df, ["GIS_street","gis_street","street","raw_street","full_address","address"])
        df["Extracted_Street"] = extract_street(df[st_col])
        df["street_clean"]     = clean_street_column(df["Extracted_Street"])
        print(f"[STEP5] Valid: {(~df['Extracted_Street'].str.startswith('ERROR:')).sum():,}")
        if save_checkpoints: _save_checkpoint(df, output_dir, "step5")
 
    if "step6" not in skip_steps:
        print("\n-- STEP 6: Cross-column duplicates ------")
        df = flag_cross_duplicates(df)
        if save_checkpoints: _save_checkpoint(df, output_dir, "step6")
 
    if "step7" not in skip_steps:
        print("\n-- STEP 7: Address cleaning -------------")
        addr_col = _detect_col(df, ["full_address","address","raw_address"])
        df["clean_address"]  = clean_full_address(df[addr_col])
        df["address_remark"] = add_address_remark(df["clean_address"])
        df["building_name_clean"] = sanitize_characters(df["building_name_clean"])
        # FIX-10: replaced df.get() (DataFrame method, not dict) with safe column access
        lmk_col_clean = df["landmark_clean"] if "landmark_clean" in df.columns else pd.Series("", index=df.index)
        st_col_clean  = df["street_clean"]   if "street_clean"   in df.columns else pd.Series("", index=df.index)
        df["landmark_clean"] = sanitize_characters(lmk_col_clean)
        df["street_clean"]   = sanitize_characters(st_col_clean)
        if save_checkpoints: _save_checkpoint(df, output_dir, "step7")
 
    if "step8" not in skip_steps:
        print("\n-- STEP 8: Audit ------------------------")
        df_pc = _load(pincode_master); df_pc.columns = df_pc.columns.str.strip()
        df_ar = _load(area_master);    df_ar.columns = df_ar.columns.str.strip()
        df = run_audit(df, df_pc, df_ar, name_col="building_name_clean")
        if save_checkpoints: _save_checkpoint(df, output_dir, "step8")
 
    _save_final(df, output_dir)
    print(f"\n[DONE] {time.time()-t0:.1f}s  |  {len(df):,} rows\n" + "="*60)
    return df
 
def run_pipeline_chunked(input_path, chunksize=50_000, **kwargs):
    print("[CHUNKED] Loading full file ...")
    df_full = _load(input_path).fillna("")
    geo     = kwargs.pop("pincode_geo", PATHS["pincode_geo"])
    df_full = assign_pincode(df_full, geo)
    chunks  = [df_full.iloc[i:i+chunksize].copy() for i in range(0, len(df_full), chunksize)]
    print(f"[CHUNKED] {len(chunks)} chunks of <={chunksize:,} rows")
    results = []
    for i, chunk in enumerate(chunks, 1):
        print(f"\n[CHUNKED] Chunk {i}/{len(chunks)}")
        # FIX-7: pass chunk via _input_df so pipeline doesn't re-read from disk
        results.append(run_pipeline(skip_steps=["step0"], _input_df=chunk, **kwargs))
    return pd.concat(results, ignore_index=True)

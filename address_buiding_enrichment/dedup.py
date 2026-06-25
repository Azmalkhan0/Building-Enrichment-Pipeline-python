import pandas as pd
import jellyfish
 
def tag_duplicates(df, name_col="building_name_clean", pincode_col="given_pincode"):
    df = df.copy()
    df.columns = [c.strip() for c in df.columns]
 
    # FIX-16: filter without resetting index so all subsequent .loc[] align correctly
    valid_mask = (
        df[name_col].notna() & df[pincode_col].notna() &
        (df[name_col].astype(str).str.strip() != "") &
        (df[pincode_col].astype(str).str.strip() != "")
    )
    df = df[valid_mask].copy()
 
    df["is_exact_duplicate"] = df.duplicated(subset=[name_col, pincode_col], keep="first")
 
    def _phonetic(text):
        try:
            code = jellyfish.metaphone(str(text))
            return code.replace(" ", "") if code else "__EMPTY__"
        except Exception:
            return "__ERROR__"
 
    df["phonetic_code"]       = df[name_col].apply(_phonetic)
    df["cluster_size"]        = df.groupby([pincode_col, "phonetic_code"])[name_col].transform("count")
    df["in_phonetic_cluster"] = df["cluster_size"] >= 2
 
    print(f"[DEDUP] Exact duplicates: {df['is_exact_duplicate'].sum():,}")
    print(f"[DEDUP] In phonetic cluster: {df['in_phonetic_cluster'].sum():,}")
 
    before = len(df)
    df = df.drop_duplicates(subset=[pincode_col, "phonetic_code"], keep="first")
    df = df.sort_values([pincode_col, "phonetic_code", name_col]).reset_index(drop=True)
    print(f"[DEDUP] Rows removed: {before - len(df):,}  ({before:,} -> {len(df):,})")
    return df

import pandas as pd
import geopandas as gpd
import numpy as np
 
def assign_pincode(df, geojson_path, lat_col="given_lat", lon_col="given_long", output_col="given_pincode"):
    print("[GEO] Loading pincode polygon data ...")
    gdf_pins = gpd.read_file(geojson_path)
    if gdf_pins.crs is None: gdf_pins = gdf_pins.set_crs(epsg=4326)
    else: gdf_pins = gdf_pins.to_crs(epsg=4326)
    gdf_pins["_pincode"] = gdf_pins["Pincode"].astype(str)
    gdf_pins = gdf_pins[["_pincode", "geometry"]]
 
    df = df.copy()
    df[lat_col]  = pd.to_numeric(df[lat_col],  errors="coerce")
    df[lon_col]  = pd.to_numeric(df[lon_col],  errors="coerce")
    valid_mask   = df[lat_col].notna() & df[lon_col].notna()
 
    gdf_pts = gpd.GeoDataFrame(
        df[valid_mask].copy(),
        geometry=gpd.points_from_xy(df.loc[valid_mask, lon_col], df.loc[valid_mask, lat_col]),
        crs="EPSG:4326",
    )
 
    joined = gpd.sjoin(gdf_pts, gdf_pins, how="left", predicate="intersects")
    # FIX-8: deduplicate on index BEFORE extracting values — sjoin can produce
    # multiple rows per input point when a point touches multiple polygon edges.
    joined = joined[~joined.index.duplicated(keep="first")]
 
    no_match = joined["_pincode"].isna()
    if no_match.any():
        unmatched = gdf_pts.loc[joined.index[no_match]].drop(
            columns=["index_right", "_pincode"], errors="ignore"
        )
        nearest = gpd.sjoin_nearest(unmatched, gdf_pins, how="left")
        nearest = nearest[~nearest.index.duplicated(keep="first")]
        # FIX-8: assign by matching index, not by positional .values
        joined.loc[joined.index[no_match], "_pincode"] = nearest.loc[
            joined.index[no_match], "_pincode"
        ]
 
    df[output_col] = ""
    # FIX-8: use index-aligned assignment
    df.loc[joined.index, output_col] = joined["_pincode"].values
    df.drop(columns=["geometry"], errors="ignore", inplace=True)
 
    matched = (df[output_col] != "").sum()
    print(f"[GEO] Pincode assigned: {matched:,}  |  Unmatched: {len(df)-matched:,}")
    return df

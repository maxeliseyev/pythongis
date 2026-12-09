import logging
import geopandas as gpd


def aggregate(points, districts):
    if points.crs is None or districts.crs is None:
        raise ValueError("Missing CRS: inspect the source metadata")
    if not districts["district_id"].is_unique:
        raise ValueError("district_id must be unique")
    if not points["point_id"].is_unique:
        raise ValueError("point_id must be unique")
    for layer in (points, districts):
        if layer.geometry.isna().any() or layer.geometry.is_empty.any():
            raise ValueError("Missing/empty geometry")
        if not layer.is_valid.all():
            raise ValueError("Invalid geometry")
    metric = districts.estimate_utm_crs()
    districts = districts.to_crs(metric).reset_index(drop=True)
    points = points.to_crs(metric)
    joined = gpd.sjoin(
        points, districts[["district_id", "geometry"]], how="left", predicate="within"
    )
    hits = joined[joined["index_right"].notna()].copy()
    matched_ids = set(hits["point_id"])
    unmatched = points[~points["point_id"].isin(matched_ids)].copy()
    multiple = hits["point_id"].duplicated(keep=False)
    if multiple.any():
        raise ValueError("Overlapping districts: resolve multiple matches")
    counts = hits.groupby("district_id").size()
    result = districts.copy()
    result["n_points"] = result["district_id"].map(counts).fillna(0).astype(int)
    result["area_km2"] = result.area / 1_000_000
    if (result["area_km2"] <= 0).any():
        raise ValueError("Non-positive area")
    result["density"] = result["n_points"] / result["area_km2"]
    assert len(matched_ids) + len(unmatched) == len(points)
    assert result["n_points"].sum() == len(matched_ids)
    logging.getLogger(__name__).info(
        "Total: %s, matched: %s, unmatched: %s", len(points), len(matched_ids), len(unmatched)
    )
    return result, unmatched

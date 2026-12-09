from pathlib import Path
import geopandas as gpd
import matplotlib.pyplot as plt


def aggregate(points, districts):
    if points.crs is None or districts.crs is None:
        raise ValueError('Missing CRS: inspect the source metadata')
    if not districts['district_id'].is_unique:
        raise ValueError('district_id must be unique')
    if not points['point_id'].is_unique:
        raise ValueError('point_id must be unique')
    for layer in (points, districts):
        if layer.geometry.isna().any() or layer.geometry.is_empty.any():
            raise ValueError('Missing/empty geometry')
        if not layer.is_valid.all():
            raise ValueError('Invalid geometry')
    metric = districts.estimate_utm_crs()
    districts = districts.to_crs(metric).reset_index(drop=True)
    points = points.to_crs(metric)
    joined = gpd.sjoin(points, districts[['district_id', 'geometry']],
                       how='left', predicate='within')
    hits = joined[joined['index_right'].notna()].copy()
    matched_ids = set(hits['point_id'])
    unmatched = points[~points['point_id'].isin(matched_ids)].copy()
    multiple = hits['point_id'].duplicated(keep=False)
    if multiple.any():
        raise ValueError('Overlapping districts: resolve multiple matches')
    counts = hits.groupby('district_id').size()
    result = districts.copy()
    result['n_points'] = result['district_id'].map(counts).fillna(0).astype(int)
    result['area_km2'] = result.area / 1_000_000
    if (result['area_km2'] <= 0).any():
        raise ValueError('Non-positive area')
    result['density'] = result['n_points'] / result['area_km2']
    assert len(matched_ids) + len(unmatched) == len(points)
    assert result['n_points'].sum() == len(matched_ids)
    print(f'Total: {len(points)}, matched: {len(matched_ids)}, '
          f'unmatched: {len(unmatched)}')
    return result, unmatched


if __name__ == '__main__':
    out = Path('output')
    out.mkdir(exist_ok=True)
    points = gpd.read_file('data/raw/points.geojson')
    districts = gpd.read_file('data/raw/districts.gpkg')
    result, unmatched = aggregate(points, districts)
    result.to_file(out / 'density.gpkg', layer='density')
    result.to_crs(4326).to_file(out / 'density.geojson')
    if not unmatched.empty:
        unmatched.to_crs(4326).to_file(out / 'points_unmatched.geojson')
    ax = result.plot(column='density', legend=True, cmap='viridis')
    ax.set_title('POI density (count/km²)')
    ax.set_axis_off()
    ax.figure.savefig(out / 'density.png', dpi=150, bbox_inches='tight')
    plt.close(ax.figure)

from pathlib import Path
import json
import geopandas as gpd
import numpy as np
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box, Point


def create_demo(raw: Path) -> None:
    """Create the synthetic practice dataset in an empty directory."""
    raw = Path(raw)
    if raw.exists() and any(raw.iterdir()):
        raise SystemExit('Use an empty data/raw folder.')
    raw.mkdir(parents=True, exist_ok=True)

    # Three adjacent 1 km² districts in a fictional local study area.
    x, y = 400000, 6100000
    crs = 'EPSG:32637'
    districts = gpd.GeoDataFrame(
        {'district_id': ['A', 'B', 'C']},
        geometry=[box(x + i * 1000, y, x + (i + 1) * 1000, y + 1000)
                  for i in range(3)], crs=crs,
    )
    districts.to_file(raw / 'districts.gpkg', layer='districts')
    for i, name in enumerate(['Districts-North', 'DISTRICTS south',
                              'districts_final']):
        districts.iloc[[i]].rename(
            columns={'district_id': 'dist_id'}).to_file(raw / f'{name}.shp')

    coords = [(100, 100), (300, 500), (1100, 100), (1500, 800),
              (-100, 500), (3500, 500)]
    points = gpd.GeoDataFrame(
        {'point_id': list(range(1, 7)),
         'name': [f'Demo POI {i}' for i in range(1, 7)]},
        geometry=[Point(x + dx, y + dy) for dx, dy in coords], crs=crs,
    ).to_crs(4326)
    points.to_file(raw / 'points.geojson', driver='GeoJSON')
    points.to_file(raw / 'amenities.geojson', driver='GeoJSON')
    points.assign(lon=points.geometry.x, lat=points.geometry.y).drop(
        columns='geometry').to_csv(raw / 'points.csv', index=False)

    # Offline Overpass-shaped payload: synthetic points, not OSM data.
    payload = {'elements': [
        {'type': 'node', 'id': int(r.point_id), 'lon': r.geometry.x,
         'lat': r.geometry.y, 'tags': {'name': r['name']}}
        for _, r in points.iterrows()
    ]}
    (raw / 'overpass_demo.json').write_text(
        json.dumps(payload, indent=2), encoding='utf-8')

    # Float reflectance, already calibrated. Same grid for all bands.
    red = np.full((100, 300), 0.2, dtype='float32')
    nir = np.full_like(red, 0.6)
    nir[:, 100:200] = 0.3
    nir[:, 200:] = 0.2
    red[:10, :10] = -9999
    nir[:10, :10] = -9999
    scl = np.full(red.shape, 4, dtype='uint8')
    scl[20:40, 20:40] = 9
    scl[:10, :10] = 0
    profile = dict(driver='GTiff', width=300, height=100, count=1,
                   crs=crs, transform=from_origin(x, y + 1000, 10, 10),
                   compress='lzw')
    for name, array, nodata in [('B04', red, -9999),
                                ('B08', nir, -9999), ('SCL', scl, 0)]:
        with rasterio.open(raw / f'{name}.tif', 'w', **profile,
                           dtype=str(array.dtype), nodata=nodata) as dst:
            dst.write(array, 1)
    print('Demo data created: 3 districts, 6 points, 3 rasters.')


if __name__ == '__main__':
    for folder in [Path('data/processed'), Path('output')]:
        folder.mkdir(parents=True, exist_ok=True)
    create_demo(Path('data/raw'))

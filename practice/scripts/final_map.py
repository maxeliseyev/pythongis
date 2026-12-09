from pathlib import Path
import json
import html
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.warp import transform_bounds
from matplotlib import colormaps
import folium
from folium.plugins import MarkerCluster, HeatMap
from density import aggregate


def parse_overpass(payload):
    rows = []
    for el in payload['elements']:
        loc = el if el['type'] == 'node' else el.get('center', {})
        if 'lon' not in loc or 'lat' not in loc:
            continue
        rows.append(dict(point_id=f"{el['type']}/{el['id']}",
                         name=el.get('tags', {}).get('name') or 'POI',
                         lon=loc['lon'], lat=loc['lat']))
    if not rows:
        raise ValueError('API returned no usable coordinates')
    df = pd.DataFrame(rows).drop_duplicates('point_id')
    return gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df.lon, df.lat),
                            crs=4326)


def ndvi_rgba_bounds(path):
    """Turn a GeoTIFF into an RGBA array and Leaflet [[south, west], [north, east]] bounds."""
    with rasterio.open(path) as src:
        if src.crs is None:
            raise ValueError('NDVI raster has no CRS')
        data = src.read(1, masked=True).astype('float32')
        bounds = transform_bounds(src.crs, 'EPSG:4326', *src.bounds)
    values = np.ma.filled(data, np.nan)
    normalized = np.clip((values + 1) / 2, 0, 1)
    rgba = (colormaps['RdYlGn'](normalized) * 255).astype('uint8')
    rgba[~np.isfinite(values), 3] = 0
    return rgba, [[bounds[1], bounds[0]], [bounds[3], bounds[2]]]


def make_map(points, districts, path, ndvi_path=None):
    pts, areas = points.to_crs(4326), districts.to_crs(4326)
    center = [pts.geometry.y.mean(), pts.geometry.x.mean()]
    m = folium.Map(location=center, zoom_start=13, tiles='OpenStreetMap')
    folium.Choropleth(geo_data=areas.to_json(), data=areas,
                     columns=['district_id', 'density'],
                     key_on='feature.properties.district_id',
                     fill_color='YlGnBu', legend_name='POI / km²',
                     name='Density', fill_opacity=0.65).add_to(m)
    cluster = MarkerCluster(name='POI').add_to(m)
    for _, row in pts.iterrows():
        folium.Marker([row.geometry.y, row.geometry.x],
                      popup=html.escape(str(row['name']))).add_to(cluster)
    HeatMap(list(zip(pts.geometry.y, pts.geometry.x)),
            name='Heatmap', show=False).add_to(m)
    if ndvi_path is not None and Path(ndvi_path).exists():
        rgba, ndvi_bounds = ndvi_rgba_bounds(ndvi_path)
        folium.raster_layers.ImageOverlay(
            image=rgba, bounds=ndvi_bounds, name='NDVI',
            opacity=0.6, show=False, interactive=True).add_to(m)
    minx, miny, maxx, maxy = areas.total_bounds
    m.fit_bounds([[miny, minx], [maxy, maxx]])
    folium.LayerControl().add_to(m)
    m.save(path)


if __name__ == '__main__':
    payload = json.loads(Path('data/raw/overpass_demo.json').read_text())
    points = parse_overpass(payload)
    districts = gpd.read_file('data/raw/districts.gpkg')
    result, unmatched = aggregate(points, districts)
    Path('output').mkdir(exist_ok=True)
    make_map(points, result, 'output/demo_map.html', 'output/ndvi.tif')

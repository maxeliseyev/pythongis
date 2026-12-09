import pytest

from density import aggregate
from final_map import make_map, ndvi_rgba_bounds, parse_overpass
from ndvi import calculate_ndvi


def test_api_parser(overpass_payload):
    points = parse_overpass(overpass_payload)
    assert len(points) == 6
    assert points.point_id.is_unique
    assert points.crs.to_epsg() == 4326
    with pytest.raises(ValueError):
        parse_overpass({'elements': []})


def test_map_contains_density_and_ndvi(points, districts, demo_raw, tmp_path):
    result, _ = aggregate(points, districts)
    ndvi_path = tmp_path / 'ndvi.tif'
    calculate_ndvi(
        demo_raw / 'B04.tif', demo_raw / 'B08.tif',
        demo_raw / 'SCL.tif', ndvi_path,
    )
    out = tmp_path / 'map.html'
    make_map(points, result, out, ndvi_path)
    html = out.read_text(encoding='utf-8')
    assert 'Density' in html
    assert 'NDVI' in html


def test_ndvi_overlay_bounds(demo_raw, tmp_path):
    ndvi_path = tmp_path / 'ndvi.tif'
    calculate_ndvi(
        demo_raw / 'B04.tif', demo_raw / 'B08.tif',
        demo_raw / 'SCL.tif', ndvi_path,
    )
    rgba, bounds = ndvi_rgba_bounds(ndvi_path)
    assert rgba.shape == (100, 300, 4)
    assert rgba[..., 3].min() == 0
    (south, west), (north, east) = bounds
    assert south < north and west < east
    assert -90 <= south <= 90 and -180 <= west <= 180

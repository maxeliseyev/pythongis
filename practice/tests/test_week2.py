import geopandas as gpd
import numpy as np
from shapely.geometry import Point

from density import aggregate


def test_spatial_balance(points, districts):
    result, unmatched = aggregate(points, districts)
    assert result.n_points.tolist() == [2, 2, 0]
    assert len(unmatched) == 2
    np.testing.assert_allclose(result.area_km2, [1, 1, 1])
    np.testing.assert_allclose(result.density, [2, 2, 0])


def test_boundary_predicates(districts):
    boundary = gpd.GeoDataFrame(
        geometry=[Point(401000, 6100500)], crs=districts.crs)
    assert gpd.sjoin(boundary, districts, predicate='within').empty
    assert len(gpd.sjoin(boundary, districts, predicate='intersects')) == 2


def test_area_is_metric(points, districts):
    result, _ = aggregate(points, districts)
    assert result.crs.is_projected
    assert result.crs.to_epsg() != 4326


def test_zero_district_is_kept(points, districts):
    result, _ = aggregate(points, districts)
    zero = result[result.district_id == 'C']
    assert len(zero) == 1
    assert zero.n_points.item() == 0

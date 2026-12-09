import numpy as np
import rasterio

from ndvi import calculate_ndvi


def test_ndvi_values_and_grid(demo_raw, tmp_path):
    out = tmp_path / 'ndvi.tif'
    ndvi = calculate_ndvi(
        demo_raw / 'B04.tif', demo_raw / 'B08.tif',
        demo_raw / 'SCL.tif', out,
    )
    assert np.isfinite(ndvi).sum() == 29500

    with rasterio.open(out) as src, rasterio.open(demo_raw / 'B04.tif') as red:
        assert (src.crs, src.transform, src.shape) == (red.crs, red.transform, red.shape)
        assert src.nodata == -9999
        data = src.read(1, masked=True)
        assert data.count() == 29500
        np.testing.assert_allclose(
            [data[50, 50], data[50, 150], data[50, 250]],
            [0.5, 0.2, 0.0], atol=1e-6,
        )


def test_masked_pixels_are_nodata(demo_raw, tmp_path):
    out = tmp_path / 'ndvi.tif'
    calculate_ndvi(
        demo_raw / 'B04.tif', demo_raw / 'B08.tif',
        demo_raw / 'SCL.tif', out,
    )
    with rasterio.open(out) as src:
        data = src.read(1, masked=True)
        assert data[25, 25] is np.ma.masked
        assert data[5, 5] is np.ma.masked

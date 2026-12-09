from pathlib import Path
import numpy as np
import rasterio
import matplotlib.pyplot as plt
from rasterio.warp import reproject, Resampling


def reflectance(src, scale=1.0, offset=0.0):
    # The demo is already reflectance. For actual DN set scale/offset
    # using the metadata of each original band.
    return src.read(1, masked=True).astype('float32').filled(np.nan) * scale + offset


def calculate_ndvi(red_path, nir_path, scl_path, out_path):
    with rasterio.open(red_path) as r, rasterio.open(nir_path) as n:
        for src in (r, n):
            print(src.name, src.crs, src.shape, src.dtypes)
        if r.crs is None or (r.crs, r.transform, r.shape) != (n.crs, n.transform, n.shape):
            raise ValueError('Bands must have the same valid CRS and grid')
        red, nir = reflectance(r), reflectance(n)
        profile = r.profile.copy()
        denominator = nir + red
        valid = np.isfinite(red) & np.isfinite(nir) & (denominator != 0)
        ndvi = np.full(red.shape, np.nan, dtype='float32')
        np.divide(nir-red, denominator, out=ndvi, where=valid)
        if scl_path is not None:
            # Nearest-neighbor alignment for categorical SCL.
            with rasterio.open(scl_path) as s:
                scl = np.zeros(r.shape, dtype='uint8')
                reproject(source=s.read(1), destination=scl,
                          src_transform=s.transform, src_crs=s.crs,
                          src_nodata=s.nodata, dst_transform=r.transform,
                          dst_crs=r.crs, dst_nodata=0,
                          resampling=Resampling.nearest)
            ndvi[np.isin(scl, [0, 1, 3, 8, 9, 10, 11])] = np.nan
    finite = np.isfinite(ndvi)
    print(f'Valid pixels: {finite.sum()} / {ndvi.size}')
    if not finite.any():
        raise ValueError('No valid NDVI pixels')
    print('NDVI range:', np.nanmin(ndvi), np.nanmax(ndvi))
    profile.update(driver='GTiff', dtype='float32', count=1,
                   nodata=-9999, compress='lzw')
    with rasterio.open(out_path, 'w', **profile) as dst:
        dst.write(np.where(finite, ndvi, -9999).astype('float32'), 1)
    return ndvi


if __name__ == '__main__':
    raw, out = Path('data/raw'), Path('output')
    out.mkdir(exist_ok=True)
    ndvi = calculate_ndvi(raw/'B04.tif', raw/'B08.tif',
                          raw/'SCL.tif', out/'ndvi.tif')
    fig, ax = plt.subplots(figsize=(8, 4))
    im = ax.imshow(ndvi, cmap='RdYlGn', vmin=-1, vmax=1)
    ax.set_title('NDVI (synthetic reflectance)')
    ax.set_axis_off()
    fig.colorbar(im, ax=ax, label='NDVI')
    fig.savefig(out/'ndvi.png', dpi=150, bbox_inches='tight')
    plt.close(fig)

from pathlib import Path

import pytest

from normalize_shp import batch_normalize_shapefiles, slugify


def test_slugify_rules():
    assert slugify('Districts-North') == 'districts_north'
    assert slugify('DISTRICTS south') == 'districts_south'
    assert slugify('roads_final') == 'roads_final'
    with pytest.raises(ValueError):
        slugify('---')


def test_batch_normalizes_families(demo_raw, tmp_path):
    out = tmp_path / 'processed'
    batch_normalize_shapefiles(demo_raw, out)
    stems = {p.stem for p in out.glob('*.shp')}
    assert stems == {'districts_north', 'districts_south', 'districts_final'}


def test_batch_refuses_to_overwrite(demo_raw, tmp_path):
    out = tmp_path / 'processed'
    batch_normalize_shapefiles(demo_raw, out)
    with pytest.raises(FileExistsError):
        batch_normalize_shapefiles(demo_raw, out)


def test_incomplete_family_stops_before_copy(tmp_path):
    raw = tmp_path / 'raw'
    raw.mkdir()
    (raw / 'broken.shp').write_bytes(b'')
    (raw / 'broken.shx').write_bytes(b'')
    with pytest.raises(ValueError):
        batch_normalize_shapefiles(raw, tmp_path / 'processed')
    assert not (tmp_path / 'processed').exists() or not any(
        (tmp_path / 'processed').iterdir())

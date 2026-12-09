from pathlib import Path
import json
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))

from make_demo import create_demo  # noqa: E402


@pytest.fixture()
def demo_raw(tmp_path):
    """Create a fresh synthetic dataset for one test."""
    raw = tmp_path / 'raw'
    create_demo(raw)
    return raw


@pytest.fixture()
def districts(demo_raw):
    import geopandas as gpd
    return gpd.read_file(demo_raw / 'districts.gpkg')


@pytest.fixture()
def points(demo_raw):
    import geopandas as gpd
    return gpd.read_file(demo_raw / 'points.geojson')


@pytest.fixture()
def overpass_payload(demo_raw):
    return json.loads((demo_raw / 'overpass_demo.json').read_text(encoding='utf-8'))

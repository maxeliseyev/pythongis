"""Command-line interface for the synthetic GIS workflow."""

import argparse
import json
import logging
import sys
import tomllib
from pathlib import Path

LOG = logging.getLogger(__name__)


def run(command: str, root: Path) -> None:
    """Run one workflow stage relative to root, without changing directory."""
    raw, out = root / "data/raw", root / "output"
    if command == "demo":
        from .make_demo import create_demo

        create_demo(raw)
    elif command == "normalize":
        from .normalize_shp import batch_normalize_shapefiles

        batch_normalize_shapefiles(raw, root / "data/processed")
    elif command == "density":
        import geopandas as gpd
        import matplotlib.pyplot as plt
        from .density import aggregate

        points = gpd.read_file(raw / "points.geojson")
        districts = gpd.read_file(raw / "districts.gpkg")
        result, unmatched = aggregate(points, districts)
        out.mkdir(parents=True, exist_ok=True)
        result.to_file(out / "density.gpkg", layer="density")
        result.to_crs(4326).to_file(out / "density.geojson")
        unmatched_path = out / "points_unmatched.geojson"
        if not unmatched.empty:
            unmatched.to_crs(4326).to_file(unmatched_path)
        else:
            unmatched_path.unlink(missing_ok=True)
        ax = result.plot(column="density", legend=True, cmap="viridis")
        ax.set_title("POI density (count/km²)")
        ax.set_axis_off()
        ax.figure.savefig(out / "density.png", dpi=150, bbox_inches="tight")
        plt.close(ax.figure)
    elif command == "ndvi":
        import matplotlib.pyplot as plt
        from .ndvi import calculate_ndvi

        out.mkdir(parents=True, exist_ok=True)
        ndvi = calculate_ndvi(raw / "B04.tif", raw / "B08.tif", raw / "SCL.tif", out / "ndvi.tif")
        fig, ax = plt.subplots(figsize=(8, 4))
        image = ax.imshow(ndvi, cmap="RdYlGn", vmin=-1, vmax=1)
        ax.set_title("NDVI (synthetic reflectance)")
        ax.set_axis_off()
        fig.colorbar(image, ax=ax, label="NDVI")
        fig.savefig(out / "ndvi.png", dpi=150, bbox_inches="tight")
        plt.close(fig)
    elif command == "map":
        import geopandas as gpd
        from .density import aggregate
        from .final_map import make_map, parse_overpass

        points = parse_overpass(
            json.loads((raw / "overpass_demo.json").read_text(encoding="utf-8"))
        )
        districts = gpd.read_file(raw / "districts.gpkg")
        result, _ = aggregate(points, districts)
        out.mkdir(parents=True, exist_ok=True)
        make_map(points, result, out / "demo_map.html", out / "ndvi.tif")
    else:
        raise ValueError(f"Unknown command: {command}")
    LOG.info("Stage %s completed", command)


def main(argv: list[str] | None = None) -> int:
    """Parse options and return a shell-compatible exit status."""
    parser = argparse.ArgumentParser(description="Synthetic PythonGIS workflow")
    parser.add_argument("command", choices=["demo", "normalize", "density", "ndvi", "map"])
    parser.add_argument("--root", type=Path, help="project directory; overrides config")
    parser.add_argument("--config", type=Path, help="TOML configuration file")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO, format="%(levelname)s: %(message)s"
    )
    try:
        config = {}
        if args.config:
            with args.config.open("rb") as stream:
                config = tomllib.load(stream)
        configured = config.get("project", {}).get("root", ".")
        if not isinstance(configured, str):
            raise ValueError("project.root must be a string")
        root = args.root if args.root is not None else Path(configured)
        if args.root is None and args.config and not root.is_absolute():
            root = args.config.resolve().parent / root
        run(args.command, root)
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        LOG.error("%s", exc)
        LOG.debug("Details", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())

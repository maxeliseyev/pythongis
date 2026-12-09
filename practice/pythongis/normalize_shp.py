from pathlib import Path
import re
import logging
import shutil


def slugify(stem: str) -> str:
    name = re.sub(r"[\s_-]+", "_", stem.strip().lower())
    if not name or not name.strip("_"):
        raise ValueError(f"Empty normalized name: {stem!r}")
    return name


def batch_normalize_shapefiles(src: Path, dst: Path) -> None:
    if src.resolve() == dst.resolve():
        raise ValueError("Source and destination must differ")
    dst.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in src.iterdir() if p.is_file())
    shapefiles = [p for p in files if p.suffix.lower() == ".shp"]
    plan, seen = [], set()
    suffixes = {
        ".shp",
        ".shx",
        ".dbf",
        ".prj",
        ".cpg",
        ".shp.xml",
        ".sbn",
        ".sbx",
        ".qix",
        ".ain",
        ".aih",
        ".atx",
    }
    existing = {p.name.casefold() for p in dst.iterdir()}
    for shp in shapefiles:
        prefix = shp.stem.casefold() + "."
        family = [
            p
            for p in files
            if p.name.casefold().startswith(prefix) and p.name[len(shp.stem) :].lower() in suffixes
        ]
        extensions = {p.name[len(shp.stem) :].lower() for p in family}
        if not {".shp", ".shx", ".dbf"} <= extensions:
            raise ValueError(f"Incomplete shapefile: {shp.name}")
        if ".prj" not in extensions:
            logging.getLogger(__name__).warning("Missing CRS file: %s", shp.name)
        for p in family:
            suffix = p.name[len(shp.stem) :].lower()
            target = dst / (slugify(shp.stem) + suffix)
            key = target.name.casefold()
            if key in seen or key in existing:
                raise FileExistsError(target)
            seen.add(key)
            plan.append((p, target))
    # Validate the full plan before writing any file.
    for source, target in plan:
        shutil.copy2(source, target)
    logging.getLogger(__name__).info("Layers: %s; files copied: %s", len(shapefiles), len(plan))

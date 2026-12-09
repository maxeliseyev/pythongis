## Рабочая программа 4-недельного интенсива

Каркас курса: неделя 1 — Python и файлы, неделя 2 — GeoPandas, неделя 3 — растры, неделя 4 — API + Folium + финальный проект. Добавлены готовые фрагменты кода, ссылки на открытые курсы и датасеты, шаблон окружения.

Лицензия материалов, на которые опирается курс (AutoGIS / Geo-Python, University of Helsinki): CC BY 4.0. Имеет смысл явно указать это студентам и сохранить ссылку на первоисточник в каждом notebook.

---

## 0. Как пользоваться этим документом

### Для преподавателя

1. Перед стартом поставьте одно общее conda/mamba-окружение (файл `environment.yml` лежит рядом с этим гайдом).
2. Каждую неделю начинайте с 15-минутного «моста из QGIS»: покажите ту же операцию кнопкой, затем тем же действием в коде.
3. Сдавать только Jupyter Notebook (`.ipynb`) с markdown-комментарием **над каждым кодовым блоком**: одна фраза «что здесь происходит».
4. Не раздувайте первую неделю синтаксисом ради синтаксиса. Любое `for` / `if` должно трогать shapefile или CSV с координатами.

### Для студента

Минимальный ритм: 6–8 часов в неделю (2 часа разбор + 4–6 часов практика). Если синтаксис Python ещё пугает — до старта или параллельно с неделей 1 пройдите первые три урока Geo-Python (ссылки ниже).

### Что должно получиться к концу курса

| Неделя | Артефакт |
| --- | --- |
| 1 | Скрипт пакетной нормализации shapefile |
| 2 | Notebook: точки + полигоны → плотность → GeoPackage/GeoJSON |
| 3 | GeoTIFF NDVI + картинка matplotlib |
| 4 | HTML-карта Folium + короткий отчёт «что посчитано и почему это не врёт» |

---

## 1. Подготовка окружения

GeoPandas, Fiona и Rasterio тянут GDAL. Ставить их «голым» `pip` по одному пакету — самый частый способ сломать себе первую неделю. Ставьте через **conda-forge** или **mamba**.

### 1.1. Установка Miniforge / Mambaforge

- Miniforge: https://github.com/conda-forge/miniforge
- Краткая инструкция AutoGIS: https://autogis-site.readthedocs.io/en/latest/course-info/installing-python.html
- Готовое окружение AutoGIS: https://autogis-site.readthedocs.io/en/latest/course-info/create-python-gis-environment.html

### 1.2. Создание окружения

Файл `environment.yml` из комплекта курса:

```bash
mamba env create -f environment.yml
mamba activate pythongis
python -c "import geopandas, rasterio, folium; print('ok')"
```

Если mamba нет:

```bash
conda env create -f environment.yml
conda activate pythongis
```

После активации запустите Jupyter из этого окружения:

```bash
jupyter lab
```

### 1.3. Структура папки студента

Предложите всем завести одинаковое дерево — меньше путаницы с путями:

```text
pythongis-course/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
├── scripts/
└── output/
```

Правило курса: **исходники в `data/raw` не перезаписываем**. Скрипт пишет только в `data/processed` и `output`.

### 1.4. Почему не pip по одному пакету

Коротко, чтобы студент не спорил: GDAL, PROJ и GEOS должны быть одной сборки. conda-forge собирает их согласованно. Если окружение всё же сломалось — не «долечивать» pip-ом, а удалить и создать заново:

```bash
mamba env remove -n pythongis
mamba env create -f environment.yml
```

---

## 2. QGIS ↔ Python

Держите эту таблицу на слайде всю первую половину курса. Это главный антистресс для ГИС-специалиста.

| Действие в QGIS | Код |
| --- | --- |
| Слой → Добавить векторный слой | `gpd.read_file(path)` |
| Сохранить слой как… | `gdf.to_file(path)` / `gdf.to_file(path, driver="GPKG")` |
| Свойства слоя → Источник → CRS | `gdf.crs` |
| Экспорт с другим CRS | `gdf.to_crs(epsg)` |
| Выборка по атрибуту | `gdf[gdf["type"] == "pharmacy"]` |
| Калькулятор поля | `gdf["density"] = gdf["n"] / gdf.area * 1e6` |
| Соединение по расположению | `gpd.sjoin(points, polygons, predicate="within")` |
| Вектор → Инструменты геообработки → Обрезка / пересечение | `gpd.overlay(a, b, how="intersection")` |
| Переименовать / пакетная обработка файлов | цикл `pathlib.Path.iterdir()` + `shutil.copy2` |
| Растр → Калькулятор растров (NDVI) | `(nir - red) / (nir + red)` в NumPy |
| Добавить растр | `rasterio.open(path)` |
| Быстрая веб-карта | Folium / `explore()` у GeoPandas |

---

## 3. Неделя 1. Python-база + первый скрипт автоматизации

**Цель недели.** Студент без страха перед синтаксисом пишет первый работающий ГИС-скрипт.

**Результат.** Скрипт, который приводит хаотично названные shapefile к единому формату и складывает копии в новую папку.

**Тайминг (рекомендация преподавателю).**

| День | Фокус | Часы |
| --- | --- | --- |
| 1 | Переменные, типы, строки, f-строки, pathlib | 2 |
| 2 | Списки, словари, `for`, `if` | 2 |
| 3 | Практика: обход папки shapefile | 2–3 |
| 4 | Доводка скрипта, markdown-комментарии, сдача | 2 |

### 3.1. Аналогии «ГИС → Python»

Не учите Python как студентам-программистам. Говорите на языке слоя:

- `list` — набор объектов слоя (или набор файлов в каталоге);
- `dict` — атрибутивная таблица одной записи: `{"name": "Центр", "pop": 12000}`;
- `for item in items` — пакетная обработка каждого объекта / файла;
- `if` — выборка по атрибуту или по имени файла;
- `str.replace()` / `str.lower()` — нормализация названий слоёв;
- функция — повторно используемый инструмент геообработки.

### 3.2. Что читать, если синтаксис ещё сырой

Geo-Python (University of Helsinki), открытый доступ:

- Главная: https://geo-python-site.readthedocs.io/
- Неделя 1 — базовые понятия: https://geo-python-site.readthedocs.io/en/latest/
- Неделя 3 — циклы и условия (самое нужное на этой неделе)
- Репозиторий: https://github.com/geo-python/site

Дополнительно:

- Официальный tutorial Python: https://docs.python.org/3/tutorial/
- `pathlib` в документации: https://docs.python.org/3/library/pathlib.html


### 3.3. Минимум синтаксиса, который реально нужен

```python
# переменные и типы — как поля в таблице
city = "Москва"
year = 2024
lon, lat = 37.62, 55.75
active = True

# список файлов / объектов
names = ["roads_2020.shp", "ROADS_2021.SHP", "roads-final.shp"]

# словарь — одна запись атрибутов
feature = {"name": "Аптека №1", "lon": 37.62, "lat": 55.75}

# f-строка — собрать новое имя файла
new_name = f"roads_{year}.shp"

# срез и методы строк
print("ROADS_2021.SHP".lower())          # roads_2021.shp
print("roads-final.shp".replace("-", "_"))

# цикл + условие
for name in names:
    if name.lower().endswith(".shp"):
        print(name)
```

### 3.4. Пути: `pathlib`, не склейка строк

В ГИС-автоматизации 80% боли — это пути. Сразу запретите `folder + "\\" + name`.

```python
from pathlib import Path

project = Path.cwd()
raw_dir = project / "data" / "raw"
out_dir = project / "data" / "processed"
out_dir.mkdir(parents=True, exist_ok=True)

# все shapefile в папке (только .shp, без .shx/.dbf)
shp_files = sorted(raw_dir.glob("*.shp"))
print(f"Найдено файлов: {len(shp_files)}")

for shp in shp_files:
    print(shp.name, "→", shp.stem, "расширение:", shp.suffix)
```

QGIS: «Каталог с исходниками» и «Папка для результата» в пакетном режиме Processing.

### 3.5. Практика недели: пакетная нормализация shapefile

**Постановка.** В `data/raw` лежит набор шейпов с разными регистрами и разделителями в именах (`Roads-North.shp`, `roads_south.SHP`, `ROADS city.shp`). Нужно скопировать **весь комплект** (`.shp .shx .dbf .prj .cpg` и т.д.) в `data/processed` с именами вида `roads_north.shp`.

Почему копируем все расширения: shapefile — это не один файл. Потерять `.prj` на первой неделе — классика.

```python
from pathlib import Path
import shutil
import re


def slugify(stem: str) -> str:
    """Привести имя слоя к единому формату: нижний регистр, подчёркивания."""
    name = stem.strip().lower()
    name = name.replace("-", "_").replace(" ", "_")
    name = re.sub(r"_+", "_", name)
    return name


def copy_shapefile_family(shp_path: Path, dest_dir: Path) -> list[Path]:
    """Скопировать все файлы с тем же stem, что и .shp."""
    copied = []
    for sibling in shp_path.parent.glob(shp_path.stem + ".*"):
        new_stem = slugify(shp_path.stem)
        dest = dest_dir / f"{new_stem}{sibling.suffix.lower()}"
        shutil.copy2(sibling, dest)
        copied.append(dest)
    return copied


def batch_normalize_shapefiles(src: Path, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    shapefiles = sorted(src.glob("*.shp"))
    if not shapefiles:
        print(f"В {src} нет .shp — проверьте путь")
        return

    for shp in shapefiles:
        files = copy_shapefile_family(shp, dst)
        print(f"{shp.name} → {slugify(shp.stem)}.shp ({len(files)} файлов)")


if __name__ == "__main__":
    raw = Path("data/raw")
    processed = Path("data/processed")
    batch_normalize_shapefiles(raw, processed)
```

**Как набрать учебные данные за 10 минут.**

1. Возьмите 3–5 любых открытых шейпов (границы районов, реки, точки POI).
2. Размножьте копии и нарочно переименуйте вразнобой.
3. Либо выгрузите несколько слоёв из QGIS в одну папку без системы имён.

Готовые учебные векторы:

- `geodatasets` (NYC boroughs и др.): https://geodatasets.readthedocs.io/
- Natural Earth: https://www.naturalearthdata.com/
- Данные уроков AutoGIS: репозиторий https://github.com/Automating-GIS-processes/notebooks

Мини-заготовка «нагенерить хаос» для преподавателя:

```python
from pathlib import Path
import shutil

src = Path("data/clean/districts.shp")
raw = Path("data/raw")
raw.mkdir(parents=True, exist_ok=True)

messy_names = ["Districts-North", "DISTRICTS south", "districts_final", "Districts City"]
for name in messy_names:
    for sibling in src.parent.glob(src.stem + ".*"):
        shutil.copy2(sibling, raw / f"{name}{sibling.suffix}")
```

### 3.6. Критерии приёмки недели 1

Студент сдаёт `notebooks/week1_batch_shapefile.ipynb` или `scripts/normalize_shp.py` плюс короткий notebook с запуском.

Чеклист:

- [ ] Скрипт запускается из корня проекта без ручной смены диска в проводнике.
- [ ] Обрабатывается **семья** shapefile, не один `.shp`.
- [ ] Имена приведены к одному правилу, описанному в markdown.
- [ ] Исходники в `data/raw` не изменены.
- [ ] Над каждым блоком кода — одна фраза «что происходит».
- [ ] Есть печать: сколько файлов найдено / сколько скопировано.

### 3.7. Типичные ошибки недели 1

- Забыли `.shx/.dbf/.prj` — слой «открывается криво».
- Смешали `Path` и строку: `out_dir + filename`.
- Перезаписали исходник ( destinaton = source ).
- Цикл по `os.listdir` без фильтра `.shp` — попали служебные файлы.
- Windows-пути со слешами, скопированные из проводника в кавычках с невидимым символом.

---

## 4. Неделя 2. GeoPandas + пространственные операции

**Цель недели.** Перейти от «оперирую файлами» к «делаю пространственный анализ».

**Результат.** Notebook: на входе точки и полигоны, на выходе GeoJSON или GeoPackage с плотностью и явной проверкой «сколько точек потерялось».

### 4.1. Материалы, которые можно давать почти как есть

AutoGIS (CC BY):

- Shapely, геометрические объекты: https://autogis-site.readthedocs.io/en/latest/lessons/lesson-1/geometry-objects.html
- Введение в GeoPandas: https://autogis-site.readthedocs.io/en/latest/lessons/lesson-2/geopandas-an-introduction.html
- Пути к файлам: https://autogis-site.readthedocs.io/en/latest/lessons/lesson-2/managing-file-paths.html
- CRS и проекции: https://autogis-site.readthedocs.io/en/latest/lessons/lesson-2/map-projections.html
- Point-in-polygon: https://autogis-site.readthedocs.io/en/latest/lessons/lesson-3/point-in-polygon-queries.html
- Spatial join: https://autogis-site.readthedocs.io/en/latest/lessons/lesson-3/spatial-join.html
- Overlay: https://autogis-site.readthedocs.io/en/latest/lessons/lesson-4/overlay-analysis.html
- Сайт курса: https://autogis-site.readthedocs.io/en/latest/
- GitHub организации: https://github.com/Automating-GIS-processes
- Notebooks: https://github.com/Automating-GIS-processes/notebooks

Документация библиотек:

- GeoPandas user guide: https://geopandas.org/en/stable/docs/user_guide.html
- `sjoin`: https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html
- `overlay`: https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.overlay.html
- Shapely manual: https://shapely.readthedocs.io/
- pyproj / EPSG: https://epsg.io/

Дополнительный развёрнутый туториал по GeoPandas: https://github.com/jorisvandenbossche/geopandas-tutorial

### 4.2. Shapely за 20 минут

Нужно не «знать весь Shapely», а понимать, что колонка `geometry` в GeoPandas — это объекты Shapely.

```python
from shapely.geometry import Point, LineString, Polygon

pt = Point(37.62, 55.75)
line = LineString([(37.62, 55.75), (37.65, 55.76)])
poly = Polygon([(37.60, 55.74), (37.66, 55.74), (37.66, 55.77), (37.60, 55.77)])

print(pt.within(poly))
print(line.intersects(poly))
print(poly.area)          # в единицах CRS! в 4326 это не квадратные метры
```

QGIS: объект в режиме редактирования + инструмент «Выбрать по расположению».

Предупреждение, которое стоит произнести вслух: **площадь и длина имеют смысл только в подходящей проекции.** В EPSG:4326 `poly.area` — не км².

### 4.3. Чтение, запись, CRS

```python
import geopandas as gpd
from pathlib import Path

districts = gpd.read_file("data/raw/districts.gpkg")
print(districts.head())
print(districts.crs)
print(districts.geom_type.value_counts())

# QGIS: «Сохранить слой как…» + выбор CRS
districts_utm = districts.to_crs(32637)  # пример: UTM zone 37N для Москвы
print(districts_utm.crs)

out = Path("data/processed/districts_utm.gpkg")
districts_utm.to_file(out, layer="districts", driver="GPKG")
```

Если нет своих полигонов — возьмите учебный набор:

```python
import geodatasets

# районы Нью-Йорка — удобный полигональный слой для демо
nybb_path = geodatasets.get_path("nybb")
districts = gpd.read_file(nybb_path)
print(districts.crs)
districts.head()
```

Точки из CSV (частый вход аналитика):

```python
import pandas as pd
from shapely.geometry import Point

df = pd.read_csv("data/raw/points.csv")  # колонки lon, lat, name
gdf = gpd.GeoDataFrame(
    df,
    geometry=gpd.points_from_xy(df["lon"], df["lat"]),
    crs="EPSG:4326",
)
```

QGIS: «Добавить слой из текста с разделителями» + X=lon, Y=lat, CRS=EPSG:4326.

### 4.4. Соединение по атрибутам vs соединение по геометрии

Если путаем `merge` и `sjoin`. Разводим явно:

```python
# как Join attributes by field value
table = pd.read_csv("data/raw/population.csv")  # district_id, population
districts = districts.merge(table, on="district_id", how="left")

# как Join attributes by location
joined = gpd.sjoin(points, districts, how="left", predicate="within")
```

### 4.5. Пространственное соединение и обязательная проверка потерь

Это центральный навык недели. После `sjoin` **всегда** считаем, сколько точек не попало в полигоны.

```python
import geopandas as gpd

points = gpd.read_file("data/raw/points.geojson")
polygons = gpd.read_file("data/raw/districts.gpkg")

print("CRS точек:", points.crs)
print("CRS полигонов:", polygons.crs)

# без общей CRS sjoin либо упадёт, либо соврёт
if points.crs != polygons.crs:
    points = points.to_crs(polygons.crs)

n_before = len(points)
joined = gpd.sjoin(points, polygons, how="left", predicate="within")
n_matched = joined["index_right"].notna().sum()
n_lost = n_before - n_matched

print(f"Точек всего:     {n_before}")
print(f"Попали в полигон: {n_matched}")
print(f"Потерялись:       {n_lost} ({n_lost / n_before:.1%})")

lost = joined[joined["index_right"].isna()]
if len(lost):
    lost.to_file("output/points_unmatched.geojson")
    print("Несовпавшие точки сохранены в output/points_unmatched.geojson")
```

Почему точки «теряются» — разбор:

- точка лежит на границе, а `within` требует строго внутри → попробовать `predicate="intersects"`;
- разный CRS;
- мультиполигоны / дырки;
- точка в воде / за пределами города;
- невалидная геометрия (`polygons.is_valid`, `polygons.make_valid()`).

QGIS: Вектор → Инструменты анализа → Count points in polygon + Выбрать по расположению.

### 4.6. Overlay (обрезка, пересечение)

Неделя 1 копировала файлы. Неделя 2 обрезает слой по границе города — «прокачанная» версия того же скрипта.

```python
city = gpd.read_file("data/raw/city_boundary.gpkg")
layers = gpd.read_file("data/raw/landuse.gpkg")

if city.crs != layers.crs:
    layers = layers.to_crs(city.crs)

clipped = gpd.overlay(layers, city, how="intersection")
clipped.to_file("data/processed/landuse_city.gpkg")
```

Другие значения `how`: `"union"`, `"difference"`, `"symmetric_difference"`, `"identity"`. Картинка-схема есть в документации QGIS и в уроке AutoGIS по overlay.

### 4.7. Практический проект недели (на выбор)

#### Вариант А. Плотность точек по районам

Сценарий, который хорошо заходит: CSV с координатами объектов + полигоны районов.

```python
import geopandas as gpd

points = gpd.read_file("data/raw/amenities.geojson")      # точки
districts = gpd.read_file("data/raw/districts.gpkg")      # полигоны

# считаем площадь в метрах — переходим в метрическую проекцию
metric_crs = districts.estimate_utm_crs()
districts_m = districts.to_crs(metric_crs)
points_m = points.to_crs(metric_crs)

joined = gpd.sjoin(points_m, districts_m[["geometry"]], how="inner", predicate="within")

# сколько точек в каждом районе
counts = joined.groupby(joined.index_right).size().rename("n_points")
result = districts_m.join(counts, how="left")
result["n_points"] = result["n_points"].fillna(0).astype(int)
result["area_km2"] = result.area / 1_000_000
result["density"] = result["n_points"] / result["area_km2"]

print("Точек на входе:", len(points_m))
print("Точек после inner join:", int(result["n_points"].sum()))
print("Потеряно:", len(points_m) - int(result["n_points"].sum()))

result.to_crs(4326).to_file("output/density.geojson")
result.to_file("output/density.gpkg", layer="density")
```

Быстрый тематический рисунок:

```python
ax = result.plot(column="density", legend=True, figsize=(8, 8))
ax.set_title("Плотность объектов, ед./км²")
ax.set_axis_off()
```

#### Вариант Б. 100 шейпов: обрезка по городу + единая проекция

Цикл из недели 1 + `overlay` + `to_crs`. Можно взять 10 файлов вместо 100 — логика та же.

```python
from pathlib import Path
import geopandas as gpd

city = gpd.read_file("data/raw/city.gpkg").to_crs(32637)
src_dir = Path("data/processed")          # уже нормализованные имена с недели 1
out_dir = Path("output/clipped")
out_dir.mkdir(parents=True, exist_ok=True)

for shp in src_dir.glob("*.shp"):
    gdf = gpd.read_file(shp)
    gdf = gdf.to_crs(city.crs)
    clipped = gpd.overlay(gdf, city, how="intersection")
    clipped.to_file(out_dir / f"{shp.stem}_clip.gpkg")
    print(shp.stem, "объектов:", len(gdf), "→", len(clipped))
```

### 4.8. Критерии приёмки недели 2

- [ ] Явно напечатаны CRS обоих слоёв до операции.
- [ ] Перед `sjoin` / `overlay` CRS приведены к одному.
- [ ] Есть блок «сколько точек потерялось» и хотя бы одно предложение, почему.
- [ ] Площадь считалась в метрической проекции, не в 4326.
- [ ] Результат сохранён в GeoPackage или GeoJSON.
- [ ] Есть карта-картинка (даже простая).

### 4.9. Типичные ошибки недели 2

- `sjoin` без проверки CRS.
- Плотность = count / `gdf.area` в EPSG:4326.
- `how="inner"` спрятал потери, студент думает, что «все точки на месте».
- Чтение shapefile с кривой кодировкой атрибутов (указать `encoding="utf-8"` или работать через GPKG).
- Попытка `overlay` точка+полигон вместо `sjoin`.

---

## 5. Неделя 3. Rasterio + NumPy: базовый растровый анализ

**Цель недели.** Перейти от векторов к растрам и зафиксировать формулу: «растр — это массив NumPy плюс метаданные (CRS, transform)».

**Результат.** Файл NDVI (GeoTIFF) и цветная визуализация в matplotlib. Простая маска облачности.

Растры в полном AutoGIS стоят на 7-й неделе. Здесь мы считаем NDVI руками в QGIS / ArcGIS — не объясняем, что такое NIR, объясняем, как не потерять геопривязку при арифметике массивов.

### 5.1. Материалы

- AutoGIS, растры: https://autogis-site.readthedocs.io/en/latest/lessons/lesson-7/Raster-processing.html
- Старый, но очень ясный разбор NDVI в экосистеме AutoGIS/CSC: https://automating-gis-processes.github.io/CSC/notebooks/L5/raster-map-algebra.html
- Документация Rasterio: https://rasterio.readthedocs.io/
- NumPy indexing: https://numpy.org/doc/stable/user/basics.indexing.html
- Лабораторная UW GDA (Landsat + rasterio + NDVI) — хороший ориентир по глубине задания: https://uwgda-jupyterbook.readthedocs.io/en/latest/modules/05_Raster1_GDAL_rasterio_LS8/05_Raster1_GDAL_rasterio_LS8_Part1_exercises.html
- Lab 5 Introduction to GIS Programming (rasterio): https://geog-312.gishub.org/book/labs/lab_05.html
- Короткий туториал NDVI + rasterio: https://hatarilabs.com/ih-en/ndvi-calculation-from-landsat8-images-with-python-3-and-rasterio-tutorial

Где взять снимок:

- Copernicus Browser (Sentinel-2): https://browser.dataspace.copernicus.eu/
- USGS EarthExplorer (Landsat): https://earthexplorer.usgs.gov/
- Для демо заранее скачайте **небольшой обрезанный** фрагмент (район города, 2–3 канала). Полный Landsat на занятии не открывайте — это 10 минут ожидания и риск «у меня ноут завис».

Каналы, которые нужны:

| Спутник | Red | NIR | Облака |
| --- | --- | --- | --- |
| Landsat 8/9 OLI | B4 | B5 | QA_PIXEL |
| Sentinel-2 MSI | B04 | B08 | SCL или MSK_CLDPRB |

### 5.2. NumPy только в объёме «нужно для растра»

```python
import numpy as np

a = np.array([[10, 20, 30],
              [40, 50, 60]], dtype="float32")

print(a.shape)      # (2, 3) — строки, столбцы = высота, ширина растра
print(a[0, 1])      # одна ячейка
print(a[:, 0])      # первый столбец
print(a > 25)       # булева маска
print(np.where(a > 25, a, np.nan))
```

Broadcasting: арифметика `(nir - red) / (nir + red)` работает поэлементно по всему кадру. Это и есть калькулятор растров.

### 5.3. Открыть растр и посмотреть метаданные

```python
import rasterio
from rasterio.plot import show
import matplotlib.pyplot as plt

path = "data/raw/red.tif"

with rasterio.open(path) as src:
    print("CRS:", src.crs)
    print("Размер:", src.width, "x", src.height)
    print("Число каналов:", src.count)
    print("Тип:", src.dtypes)
    print("Transform:", src.transform)
    print("Bounds:", src.bounds)
    red = src.read(1)          # numpy-массив
    profile = src.profile.copy()

print(red.shape, red.min(), red.max())
```

QGIS: свойства растра → информация, вкладка «Информация».

`profile` потом понадобится, чтобы записать результат **с тем же CRS и transform**. Без этого получится «просто матрица», которую QGIS откроет в ячейках, но не на местности.

### 5.4. Расчёт NDVI

```python
import numpy as np
import rasterio

red_path = "data/raw/B04.tif"   # Sentinel-2 Red
nir_path = "data/raw/B08.tif"   # Sentinel-2 NIR

with rasterio.open(red_path) as red_src, rasterio.open(nir_path) as nir_src:
    assert red_src.crs == nir_src.crs, "CRS каналов не совпадают"
    assert red_src.transform == nir_src.transform, "Сетка каналов не совпадает"
    red = red_src.read(1).astype("float32")
    nir = nir_src.read(1).astype("float32")
    profile = red_src.profile.copy()

# ноль в знаменателе и nodata
np.seterr(divide="ignore", invalid="ignore")
ndvi = (nir - red) / (nir + red)
ndvi[(nir + red) == 0] = np.nan

# если в исходнике nodata = 0
ndvi[(red == 0) & (nir == 0)] = np.nan

print("NDVI min/max:", np.nanmin(ndvi), np.nanmax(ndvi))
print("Доля валидных пикселей:", np.isfinite(ndvi).mean())

profile.update(dtype="float32", count=1, nodata=np.nan, compress="lzw")
with rasterio.open("output/ndvi.tif", "w", **profile) as dst:
    dst.write(ndvi, 1)
```

Визуализация:

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(8, 8))
im = ax.imshow(ndvi, cmap="RdYlGn", vmin=-0.2, vmax=0.8)
ax.set_title("NDVI")
ax.set_axis_off()
fig.colorbar(im, ax=ax, fraction=0.046, label="NDVI")
fig.savefig("output/ndvi.png", dpi=150, bbox_inches="tight")
```

QGIS: Растр → Калькулятор растров, выражение `("nir" - "red") / ("nir" + "red")`, затем псевдоцвет RdYlGn.

### 5.5. Простая маска облачности

Два уровня сложности. Но достаточно первого.

**Порог по яркости / по NDVI** (если нет QA-канала):

```python
# грубое правило для учебного примера: очень яркие пиксели в красном канале
cloud = red > np.nanpercentile(red, 98)
ndvi_masked = np.where(cloud, np.nan, ndvi)
```

**По QA / SCL (правильный путь):**

Sentinel-2 Scene Classification (SCL): классы 3 (cloud shadow), 8–10 (cloud, cirrus) обычно маскируют.

```python
with rasterio.open("data/raw/SCL.tif") as scl_src:
    scl = scl_src.read(1)

cloud_classes = {3, 8, 9, 10}
cloud = np.isin(scl, list(cloud_classes))
ndvi_masked = ndvi.copy()
ndvi_masked[cloud] = np.nan

print("Доля облаков:", cloud.mean())
```

Для Landsat 8/9 смотрите биты QA_PIXEL в руководстве USGS — на 4-недельном курсе не разбирайте битовую маску глубоко, дайте готовую функцию или порог.

### 5.6. Чего нет на этой неделе

- Ресемплинг разнородных сеток (`rasterio.warp.reproject`).
- Совмещение Sentinel-2 10 м и 20 м «вручную на лету».
- Большие мозаики и COG на весь регион.

Если каналы уже приведены к одной сетке (мы выгрузили их обрезанными из QGIS) — этого достаточно. Можно прочитать раздел Rasterio про `reproject`: https://rasterio.readthedocs.io/en/stable/topics/reproject.html

### 5.7. Критерии приёмки недели 3

- [ ] Напечатаны CRS, размер, dtype исходных каналов.
- [ ] Каналы приведены к `float` до деления.
- [ ] Деление на ноль обработано.
- [ ] NDVI записан в GeoTIFF **с тем же transform и CRS**.
- [ ] Файл открывается в QGIS и ложится на те же координаты, что исходный снимок.
- [ ] Есть PNG/рисунок matplotlib.
- [ ] Есть хотя бы простая маска (порог или SCL).

### 5.8. Типичные ошибки недели 3

- Считали NDVI в `uint16` — получили нули и переполнения.
- Записали массив без `profile` / с другим размером.
- Смешали B8A и B08, B05 Landsat с B05 Sentinel.
- Открыли полный лист Landsat и пытались `imshow` всего кадра.
- Забыли, что два канала могут быть в разных разрешениях.

---

## 6. Неделя 4. API + интерактивная карта + финальный проект

**Цель недели.** Собрать недели 1–3 в один предъявляемый результат: данные из открытого API → пространственная агрегация → HTML-карта.

Сетевой анализ (osmnx + networkx) в курс не входит. Это отдельное направление; если нужно — это неделя 6 AutoGIS.

### 6.1. Материалы

- Folium в AutoGIS: https://autogis-site.readthedocs.io/en/latest/lessons/lesson-5/interactive-maps.html
- Статические карты AutoGIS: https://autogis-site.readthedocs.io/en/latest/lessons/lesson-5/static-maps.html
- Folium + GeoPandas gallery: https://geopandas.org/en/latest/gallery/plotting_with_folium.html
- Интерактивные карты в книге PythonGIS: https://pythongis.org/part2/chapter-08/nb/03-interactive-maps.html
- Overpass API: https://wiki.openstreetmap.org/wiki/Overpass_API
- Overpass Turbo (песочница запросов): https://overpass-turbo.eu/
- Nominatim usage policy: https://operations.osmfoundation.org/policies/nominatim/
- requests: https://requests.readthedocs.io/

### 6.2. requests + JSON

```python
import requests

url = "https://nominatim.openstreetmap.org/search"
params = {"q": "Buffalo, New York", "format": "json", "limit": 1}
headers = {"User-Agent": "pythongis-course/1.0 (student@example.com)"}

r = requests.get(url, params=params, headers=headers, timeout=30)
r.raise_for_status()
data = r.json()
print(data[0]["lat"], data[0]["lon"], data[0]["display_name"])
```

Правило этикета Nominatim: не чаще 1 запроса в секунду, обязательный User-Agent. Для группы лучше сразу идти в Overpass — он заточен под выгрузку POI.

### 6.3. Overpass: аптеки / зарядки / ДТП-заменитель

Overpass не отдаёт «официальные ДТП», но отлично отдаёт POI OSM. Для нашего курса этого достаточно: аптеки, зарядки, школы, магазины.

Запрос в Overpass Turbo можно отладить визуально, затем перенести в Python.

```python
import requests
import geopandas as gpd
import pandas as pd

query = """
[out:json][timeout:60];
area["name"="Buffalo"]["admin_level"="8"]->.searchArea;
(
  node["amenity"="pharmacy"](area.searchArea);
  way["amenity"="pharmacy"](area.searchArea);
);
out center tags;
"""

endpoint = "https://overpass-api.de/api/interpreter"
headers = {"User-Agent": "pythongis-course/1.0"}
resp = requests.post(endpoint, data={"data": query}, headers=headers, timeout=90)
resp.raise_for_status()
payload = resp.json()

rows = []
for el in payload["elements"]:
    if el["type"] == "node":
        lon, lat = el["lon"], el["lat"]
    elif "center" in el:
        lon, lat = el["center"]["lon"], el["center"]["lat"]
    else:
        continue
    tags = el.get("tags", {})
    rows.append({
        "osm_id": el["id"],
        "name": tags.get("name"),
        "lon": lon,
        "lat": lat,
    })

df = pd.DataFrame(rows)
gdf = gpd.GeoDataFrame(
    df,
    geometry=gpd.points_from_xy(df["lon"], df["lat"]),
    crs="EPSG:4326",
)
print(len(gdf), "объектов")
gdf.to_file("data/processed/pharmacies.geojson")
```

Если публичный endpoint тормозит, запасные: `https://overpass.kumi.systems/api/interpreter`.

Альтернатива без ручного QL — выгрузить точки через QGIS (QuickOSM) и положить GeoJSON в `data/raw`. Для зачёта это допустимо, но в notebook должна остаться хотя бы одна ячейка `requests`.

### 6.4. Агрегация из недели 2 на живых данных

Дальше повторяем уже знакомый пайплайн: `to_crs` → `sjoin` → count / density → проверка потерь. Не придумываем новый метод на последней неделе.

### 6.5. Folium: маркеры, кластеры, тепловая карта

```python
import folium
from folium.plugins import MarkerCluster, HeatMap

center = [gdf.geometry.y.mean(), gdf.geometry.x.mean()]
m = folium.Map(location=center, zoom_start=12, tiles="CartoDB positron")

cluster = MarkerCluster().add_to(m)
for _, row in gdf.iterrows():
    folium.Marker(
        location=[row.geometry.y, row.geometry.x],
        popup=row.get("name") or "POI",
    ).add_to(cluster)

heat = list(zip(gdf.geometry.y, gdf.geometry.x))
HeatMap(heat, radius=18, blur=12).add_to(m)

m.save("output/pharmacies_map.html")
m
```

Хорошая практика: два слоя на одной карте + LayerControl.

```python
folium.LayerControl().add_to(m)
```

Хорошие примеры кластеров и heatmap: https://pythongis.org/part2/chapter-08/nb/03-interactive-maps.html

GeoPandas умеет `gdf.explore()` — это тоже Folium под капотом и отличный «быстрый» вариант, если не хватает времени на ручную сборку карты.

### 6.6. Финальный проект (3–4 дня)

**Задание:**

1. Получить через открытый API (или Overpass) один тип точечных данных: аптеки, зарядки электромобилей, школы, пункты выдачи, станции метро.
2. Взять полигоны районов / муниципалитетов своего города (решение администрации, Humanitarian Data Exchange, OSM administrative boundary).
3. Посчитать число объектов и плотность на км².
4. Обязательно написать, сколько точек не попало в границы и почему.
5. Собрать интерактивную HTML-карту: кластеры точек + хороплет плотности.
6. Короткий markdown в начале notebook: вопрос, данные, метод, ограничение («OSM неполон», «граница города 2020 года» и т.д.).

**Тема-заменитель ДТП.** Официальные выгрузки ДТП часто требуют регистрации. Если в городе есть открытый портал (data.gov / региональный data-портал) — можно взять его CSV.

Порталы, которые стоит держать под рукой:

- Humanitarian Data Exchange: https://data.humdata.org/
- OSM Boundaries через Overpass / https://www.openstreetmap.org/
- data.gov: https://www.data.gov/
- Для РФ: data.gov.ru и региональные порталы открытых данных (качество разное — проверяйте CRS и кодировку).

### 6.7. Критерии приёмки финала

- [ ] Данные скачаны кодом или путь к ручной выгрузке описан так, что воспроизводится.
- [ ] Есть пространственная агрегация, не только «поставил маркеры».
- [ ] Есть проверка потерь join.
- [ ] Площадь в метрической проекции.
- [ ] HTML-карта открывается в браузере без запуска Python.
- [ ] В markdown есть раздел «ограничения данных».
- [ ] Код читается сверху вниз, без ручных правок ячеек «только у меня на диске C:».

### 6.8. Рекомендация для самостоятельного изучения после

- OSMnx + networkx (неделя 6 AutoGIS): https://autogis-site.readthedocs.io/en/latest/lessons/lesson-6/retrieve-data-from-openstreetmap.html
- OSMnx docs: https://osmnx.readthedocs.io/
- Книга PythonGIS (Tenkanen, Heikinheimo, Fink и др.): https://pythongis.org/

---

## 7. Методические правила (как вести курс, чтобы он не развалился)

### 7.1. Не начинайте Python «как на первом курсе CS»

У ГИС-специалиста уже есть интуиция про типы данных и циклы. Синтаксические упражнения недели 1 упаковывайте только в ГИС-контекст: переименование слоёв, фильтр по расширению, сборка пути к `.prj`.

### 7.2. Каждое действие имеет кнопку в QGIS

Перед новым методом рисуйте пару на доске: слева кнопка, справа одна строка кода. Если аналогии нет — значит, метод рано вводить.

### 7.3. Окружение общее

Один `environment.yml` на всех. Если у студента «у меня не импортируется fiona» — не чините 40 минут, пересоздайте окружение. Запасной план: Google Colab + установка через `conda-colab` или заранее собранный runtime. Colab с GDAL бывает капризным, поэтому основной путь — локальная conda.

### 7.4. Сдача = notebook + человеческий язык

Требование AutoGIS «document and communicate analysis workflow» здесь не бюрократия. ГИС-специалист привык нажимать кнопки. Фраза над ячейкой — это и есть воспроизводимость.

Шаблон ячейки, который можно вставить в шаблон курса:

```markdown
### Шаг 3. Пространственное соединение

Соединяем точки с районами по правилу within. Слева — точки, справа — полигоны.
После join считаем, сколько точек остались без района.
```

### 7.5. Политика помощи

Можно обсуждать и гуглить. Нельзя сдавать notebook, который студент не может объяснить вслух за 3 минуты. На финале — короткий разбор экрана: «покажи, где считаются потери».

---

## 8. Оценка (предлагаемая шкала)

| Компонент | Вес |
| --- | --- |
| Неделя 1. Скрипт нормализации | 15% |
| Неделя 2. sjoin + плотность + валидация | 30% |
| Неделя 3. NDVI + GeoTIFF | 25% |
| Неделя 4. Финальный проект | 30% |

Минимум зачёта: недели 2 и 4 сданы, код запускается, потери join обсуждены.

---

## 9. Каталог ссылок

### Курсы и учебники

| Ресурс | Зачем |
| --- | --- |
| https://autogis-site.readthedocs.io/en/latest/ | Основной донор уроков GeoPandas / Folium / raster |
| https://github.com/Automating-GIS-processes | Исходники, environment, старые версии |
| https://github.com/Automating-GIS-processes/notebooks | Готовые notebook’и |
| https://geo-python-site.readthedocs.io/ | Базовый синтаксис для отстающих |
| https://github.com/geo-python/site | Исходники Geo-Python |
| https://pythongis.org/ | Современная книга тех же авторов |
| https://github.com/jorisvandenbossche/geopandas-tutorial | Ещё один хороший GeoPandas-трек |
| https://uwgda-jupyterbook.readthedocs.io/ | Глубокая растровая лабораторная |
| https://geog-312.gishub.org/ | Введение в GIS programming, lab по rasterio |

### Документация инструментов

| Ресурс | Зачем |
| --- | --- |
| https://geopandas.org/ | Вектор |
| https://shapely.readthedocs.io/ | Геометрии |
| https://rasterio.readthedocs.io/ | Растр |
| https://numpy.org/doc/stable/ | Массивы |
| https://python-visualization.github.io/folium/ | Карты |
| https://docs.python.org/3/library/pathlib.html | Пути |

### Данные

| Ресурс | Зачем |
| --- | --- |
| https://geodatasets.readthedocs.io/ | Учебные векторы одной строкой |
| https://www.naturalearthdata.com/ | Страны, города, физика |
| https://browser.dataspace.copernicus.eu/ | Sentinel-2 |
| https://earthexplorer.usgs.gov/ | Landsat |
| https://overpass-turbo.eu/ | Конструктор OSM-запросов |
| https://data.humdata.org/ | Админграницы и гуманитарные слои |
| https://www.data.gov/ | Открытые данные США |

### Видео AutoGIS

Плейлист лекций предыдущих лет ищите на канале курса / страницах lesson overview, например https://autogis-site.readthedocs.io/en/latest/lessons/lesson-2/overview.html — у многих уроков встроены записи.

---

## 10. Готовый каркас notebook для студента

Скопируйте в `notebooks/_template.ipynb` как markdown-оглавление (или держите просто текстом).

```markdown
# Неделя N. Название

## Вопрос
Что считаем и зачем это нужно аналитику, а не «чтобы попробовать библиотеку».

## Данные
- источник
- дата выгрузки
- CRS исходников
- лицензия

## Метод
1. чтение
2. проверка CRS
3. операция
4. валидация (сколько объектов потеряли)
5. запись результата

## Ограничения
Что этот анализ *не* доказывает.
```

---

## 11. Чеклист преподавателя перед стартом

- [ ] Собрана папка `data/raw` с учебным хаосом shapefile (неделя 1).
- [ ] Собраны полигоны одного города + тестовый CSV с точками (неделя 2).
- [ ] Скачан и обрезан учебный Sentinel-2 / Landsat на район 10×10 км, каналы Red и NIR лежат отдельно (неделя 3).
- [ ] Проверен Overpass-запрос по выбранному городу: объектов не 5 и не 50 000 (неделя 4).
- [ ] `environment.yml` ставится на Windows и на Mac хотя бы у вас.
- [ ] Студентам разослан этот документ + yml + дерево папок.
- [ ] Договорён формат сдачи: один notebook на неделю, имя `weekN_фамилия.ipynb`.

---

## 12. Почему курс устроен именно так

AutoGIS рекомендует сначала полный Geo-Python, потом семь недель автоматизации. У интенсива этого времени нет, поэтому:

- синтаксис сжат до недели и сразу привязан к файлам;
- растры сдвинуты раньше, потому что аудитория уже знает NDVI концептуально;
- сети убраны, потому что osmnx — отдельный курс, а не «ещё одна библиотека в пятницу».

Ядро, которое нельзя выкинуть: **пути → CRS → sjoin с проверкой потерь → запись результата с метаданными**. Всё остальное — оболочка, в которой этот навык становится видимым для заказчика (карта, NDVI, HTML).

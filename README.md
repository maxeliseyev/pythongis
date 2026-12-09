# PythonGIS — практический курс «Python для ГИС-аналитика»

Одностраничный интерактивный курс: от привычных операций в QGIS к воспроизводимому пространственному анализу на Python. Четыре недели, 16 учебных сессий, 36–40 часов практики.

**Для кого:** ГИС-аналитики, картографы и специалисты, которые уверенно работают в QGIS или ArcGIS, но ещё не программировали. Опыт Python не требуется — нужны только базовые представления о слоях, атрибутах и CRS.

**Главная идея:** не изучать Python в отрыве от профессии, а переводить знакомые операции QGIS в скрипты. Каждая неделя заканчивается артефактом, который можно открыть в ГИС или браузере, и проверкой качества результата.

## Что внутри

| Неделя | Тема | Ключевые навыки | Результат |
| --- | --- | --- | --- |
| 01 | Python и файлы | `pathlib`, функции, безопасная работа с файлами | Нормализованные копии shapefile |
| 02 | Векторный анализ | pandas, GeoPandas, Shapely, CRS, spatial join | GeoPackage, карта плотности, отчёт о потерях |
| 03 | Растры и NDVI | NumPy, Rasterio, NoData, маска SCL | Геопривязанный GeoTIFF и PNG |
| 04 | API и веб-карты | HTTP, JSON, Overpass, Folium | Интерактивная HTML-карта и итоговый notebook |

На сайте также есть справочник соответствий «QGIS → Python», интерактивные лабораторные, тесты для самопроверки, шаблон notebook и раздел контроля качества с эталонными значениями. Прогресс по неделям сохраняется в браузере (`localStorage`, ключ `pythongis-progress-v1`).

## Быстрый старт

Ни сборки, ни зависимостей, ни бэкенда не нужно — весь курс лежит в одном файле `index.html`.

```bash
git clone https://github.com/maxeliseyev/pythongis.git
cd pythongis

open index.html                  # macOS
# xdg-open index.html            # Linux
# start index.html               # Windows
```

Либо поднимите локальный сервер, если браузер ограничивает `file://`:

```bash
python3 -m http.server 8000
# затем откройте http://localhost:8000
```

Сайт работает офлайн, кроме внешних ссылок и картографических тайлов в примерах Folium.

## Практикум

Кнопки «Скачать практикум» на сайте отдают `pythongis-practice.zip`. Внутри:

```text
pythongis-practice.zip
├── README.md
├── environment.yml
├── test_course.py
└── scripts/
    ├── make_demo.py        # генератор синтетических данных
    ├── normalize_shp.py    # неделя 1: пакетная нормализация shapefile
    ├── density.py          # неделя 2: sjoin, плотность, проверка потерь
    ├── ndvi.py             # неделя 3: NDVI, маска SCL, GeoTIFF
    └── final_map.py        # неделя 4: Overpass → Folium
```

Данные синтетические: они не описывают реальный город и не содержат фактических данных OSM или спутниковых снимков.

Порядок запуска из корня распакованного архива:

```bash
conda env create -f environment.yml
conda activate pythongis

python scripts/make_demo.py
python scripts/normalize_shp.py
python scripts/density.py
python scripts/ndvi.py
python scripts/final_map.py
python -m pytest -q
```

`mamba` работает так же: `mamba env create -f environment.yml`.

### Что должно получиться

| Проверка | Ожидаемое значение |
| --- | --- |
| Нормализованные слои | 3 семьи shapefile |
| Пространственный баланс | 6 точек = 4 совпавших + 2 вне районов |
| Плотность районов A / B / C | ≈ 2 / 2 / 0 объектов на км² |
| NDVI по трём полосам | ≈ 0.5 / 0.2 / 0.0 |
| Валидные пиксели после маски | 29 500 из 30 000 |
| Карта | 3 района, 6 маркеров, легенда и переключатели слоёв |

Результаты складываются в `output/`. Генератор не перезаписывает непустой `data/raw`, нормализация отказывается заменять существующие файлы. Для чистого повторного прогона распакуйте архив в новый каталог.

## Окружение

Корневой `environment.yml` совпадает с тем, что лежит в архиве практикума: Python 3.12 и диапазоны версий библиотек из `conda-forge` (это не lockfile).

```bash
conda env create -f environment.yml
conda activate pythongis
python -c "import geopandas, rasterio, folium; print('ok')"
```

GeoPandas и Rasterio используют нативные GDAL, PROJ и GEOS, поэтому не смешивайте conda и `pip` без необходимости. Если окружение сломалось, проще пересоздать его:

```bash
conda deactivate
conda env remove -n pythongis
conda env create -f environment.yml
```

## Структура репозитория

```text
pythongis/
├── index.html          # весь курс: разметка, стили и скрипты в одном файле
├── environment.yml     # окружение практикума (как в архиве)
├── vercel.json         # настройка статического деплоя (cleanUrls)
└── README.md
```

Отдельного каталога `scripts/` в репозитории нет: исходники практикума встроены в `index.html` как ZIP в `data:`-ссылке. Одна и та же base64-строка встречается дважды — в боковой панели и на главной странице.

## Разработка и публикация

Сайт статический: сборка не нужна, достаточно отредактировать `index.html`. Стили находятся в `<style>` в `<head>`, логика копирования кода, прогресса, тестов и интерактивных лабораторных — в `<script>` в конце файла. Внешних шрифтов, CDN и сборщиков нет.

### Как обновить практикум

1. Распакуйте текущий архив из сайта в каталог `practice/` и отредактируйте скрипты.
2. Пересоберите ZIP и замените обе встроенные base64-ссылки:

```python
import base64, io, re, zipfile
from pathlib import Path

root = Path("practice")
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for path in sorted(root.rglob("*")):
        if path.is_file():
            z.write(path, path.relative_to(root).as_posix())

b64 = base64.b64encode(buf.getvalue()).decode()
html = Path("index.html").read_text(encoding="utf-8")
html, count = re.subn(
    r"data:application/zip;base64,[A-Za-z0-9+/=]+",
    "data:application/zip;base64," + b64,
    html,
)
assert count == 2, count
Path("index.html").write_text(html, encoding="utf-8")
print("embedded", len(b64), "chars")
```

3. Проверьте, что обе кнопки скачивания отдают рабочий архив, а `python -m pytest -q` в нём проходит.

### Деплой

Это обычный статический сайт, поэтому подойдёт любой хостинг. Для Vercel достаточно подключить репозиторий или выполнить `vercel` в корне: `vercel.json` включает `cleanUrls`, команда сборки не нужна.

## Лицензия и атрибуция

Материалы курса опираются на открытые программы [Geo-Python](https://geo-python-site.readthedocs.io/) и [AutoGIS](https://autogis-site.readthedocs.io/en/latest/) (University of Helsinki), опубликованные под CC BY 4.0. Ссылки на первоисточники сохранены на сайте; для конкретного notebook или набора данных проверяйте его собственную лицензию. Новые упражнения, синтетические данные и эталонные скрипты — дополнения к исходной программе.

## Границы проверки

Сценарии практикума проверены на синтетическом наборе в локальном окружении. Живые запросы к API, реальные спутниковые снимки и установка conda-окружения на всех ОС не тестировались. Внешние ссылки сохранены как справочные: их доступность и лицензии наборов данных могут измениться.

# Python для ГИС-аналитика — практикум

Синтетический учебный набор: не описывает реальный город и не содержит фактических данных OSM или спутниковых снимков.

## Установка

Установите Miniforge, затем в корне распакованного архива:

```bash
conda env create -f environment.yml
conda activate pythongis
```

## Полный прогон

```bash
python scripts/make_demo.py
python scripts/normalize_shp.py
python scripts/density.py
python scripts/ndvi.py
python scripts/final_map.py
python -m pytest
```

Результаты: `output/`.

- `make_demo.py` создаёт 3 района, 6 точек, 3 shapefile-семьи и 3 растровых канала.
- `normalize_shp.py` копирует 3 слоя в `data/processed/`, не перезаписывая исходники.
- `density.py` даёт 4 совпавших и 2 несовпавших точки, плотность A/B/C ≈ 2/2/0.
- `ndvi.py` даёт NDVI 0.5/0.2/0.0 и 29 500 валидных пикселей из 30 000.
- `final_map.py` собирает `output/demo_map.html`: хороплет плотности, кластер точек и слой NDVI.

HTML открывается без Python, но требует сети для стандартных ресурсов Folium. Генератор и нормализация не перезаписывают исходники или существующие копии. Для нового чистого прогона распакуйте архив в другой каталог.

## Неделя 5: пакет и CLI

Базовые скрипты остаются в `scripts/`, а `pythongis/` — их отдельная учебная пакетная версия; изменения в одной версии не синхронизируются автоматически. Установите пакет в активированном окружении:

```bash
python -m pip install -e '.[dev]'
python -m pythongis --help
python -m pythongis demo --root ./my-project
python -m pythongis normalize --root ./my-project
python -m pythongis density --root ./my-project
python -m pythongis ndvi --root ./my-project
python -m pythongis map --root ./my-project
python -m pytest -q
python -m ruff check pythongis
python -m black --check pythongis
```

Используйте новый каталог: генератор защищает существующие данные. `--root` задаётся относительно текущего каталога; относительный `project.root` в `--config course.toml` — относительно файла конфигурации. `--root` имеет приоритет. Добавьте `--verbose` для подробностей ошибок. Пример retry для GET в `pythongis/api.py` не используется офлайн-конвейером.

Для CI опубликуйте содержимое архива в корень своего GitHub-репозитория: `.github/workflows/ci.yml` проверит установку, линтеры и тесты при push/PR. Для локальных хуков выполните в этом репозитории `pre-commit install`, затем `pre-commit run --all-files`. Установка dev-зависимостей и хуков требует сети.

## Тесты по неделям

```bash
python -m pytest tests/test_week1.py   # нормализация shapefile
python -m pytest tests/test_week2.py   # sjoin, плотность, потери
python -m pytest tests/test_week3.py   # NDVI, NoData, сетка
python -m pytest tests/test_week4.py   # Overpass, карта, слой NDVI
python -m pytest tests/test_week5.py   # CLI, конфигурация, retry
```

Тесты создают собственный синтетический набор во временном каталоге и не зависят от папки `data/`. Это позволяет проверять решения на чистом окружении.

## Структура

```text
practice/
├── environment.yml
├── pytest.ini
├── pyproject.toml
├── course.toml
├── pythongis/                 # пакет и CLI недели 5
├── .github/workflows/ci.yml   # CI для отдельного репозитория
├── .pre-commit-config.yaml
├── README.md
├── scripts/
│   ├── make_demo.py
│   ├── normalize_shp.py
│   ├── density.py
│   ├── ndvi.py
│   └── final_map.py
└── tests/
    ├── conftest.py
    ├── test_week1.py
    ├── test_week2.py
    ├── test_week3.py
    ├── test_week4.py
    └── test_week5.py
```

Примеры в курсе, требующие собственных данных, являются дополнительными. Для живых запросов соблюдайте правила API и атрибуцию OSM. Установка conda-окружения не проверена на всех ОС; эталоны проверены в локальном Python 3.13 с GeoPandas 1.1.2, Rasterio 1.5.0, Shapely 2.1.2, NumPy 2.3.5, Folium 0.20.0.

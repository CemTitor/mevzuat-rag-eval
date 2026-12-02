"""SQL aracının veritabanını chunk dosyasından kurar (app/db.py).

  uv run python -m scripts.build_db                       # .env'deki koleksiyonun parçaları
  uv run python -m scripts.build_db --collection mevzuat
"""
import argparse

from app.config import chunks_path_for, settings
from app.db import DB_PATH, build

ap = argparse.ArgumentParser()
ap.add_argument("--collection", default=settings.collection)
a = ap.parse_args()
k, m = build(chunks_path_for(a.collection))
print(f"{DB_PATH}: {k} kanun, {m} madde ({chunks_path_for(a.collection)})")

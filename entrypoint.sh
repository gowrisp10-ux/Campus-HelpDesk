#!/bin/sh
set -e
export FLASK_APP=run.py

echo "Waiting for the database..."
python - <<'PY'
import os, time
from sqlalchemy import create_engine, text
engine = create_engine(os.environ["DATABASE_URL"])
for attempt in range(40):
    try:
        with engine.connect() as c:
            c.execute(text("SELECT 1"))
        print("Database is ready.")
        break
    except Exception as e:
        print(f"  not ready ({attempt + 1}/40): {e.__class__.__name__}")
        time.sleep(3)
else:
    raise SystemExit("Database never became ready")
PY

flask init-db
flask create-admin
exec gunicorn --bind 0.0.0.0:5000 --workers 2 run:app


FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .

# Remove UTF-16 encoding and exclude Windows-only dependency
RUN python -c "from pathlib import Path; p=Path('requirements.txt'); lines=p.read_text(encoding='utf-16').splitlines(); Path('/tmp/requirements.txt').write_text('\n'.join(line for line in lines if not line.strip().lower().startswith('pywin32=='))+'\n', encoding='utf-8')" && pip install --no-cache-dir -r /tmp/requirements.txt

COPY . .

EXPOSE 8000
EXPOSE 10000

CMD ["sh", "-c", "set -e; echo 'STEP 1: Starting migrations'; alembic upgrade head; echo 'STEP 2: Migrations completed'; echo 'STEP 3: Starting Uvicorn on port' ${PORT:-10000}; exec python -u -m uvicorn main:app --host 0.0.0.0 --port ${PORT:-10000} --log-level debug"]

from python:3.13-slim AS build
workdir /app
copy requirements.txt .
run pip install --no-cache-dir --prefix=/install -r requirements.txt


from python:3.13-slim
env PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
run useradd --uid 10001 --no-create-home --shell /usr/bin/nologin app
copy --from=build /install /usr/local
RUN python -m pip uninstall -y pip setuptools wheel || true
workdir /app
copy app ./app
arg APP_VERSION=dev
env APP_VERSION=${APP_VERSION}
user 10001
expose 8000
cmd ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
FROM python:3.12-slim
WORKDIR /app
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt && useradd --create-home appuser
COPY --chown=appuser:appuser src/__init__.py src/app.py src/settings.py ./src/
COPY --chown=appuser:appuser model/model.joblib model/metadata.json ./model/
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s --start-period=30s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=3)"
CMD ["uvicorn","src.app:app","--host","0.0.0.0","--port","8000"]

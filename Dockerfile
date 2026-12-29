# Use the slim Python 3.13 runtime image
FROM python:3.13-slim
# Disable bytecode files, enable unbuffered logs, and disable pip cache
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
# Set the application working directory inside the image
WORKDIR /app
# Copy runtime requirements before app code for Docker layer caching
COPY requirements-runtime.txt .
# Install only runtime dependencies into the image
RUN pip install --no-cache-dir -r requirements-runtime.txt
# Create a non-root user for running the API
RUN useradd --create-home --uid 10001 appuser
# Copy only the application package into the image
COPY --chown=appuser:appuser app ./app
# Switch from root to the non-root application user
USER appuser
# Document that the container listens on port 8000
EXPOSE 8000
# Check the health endpoint from inside the container
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"
# Start Uvicorn on all container interfaces at port 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-use-colors"]
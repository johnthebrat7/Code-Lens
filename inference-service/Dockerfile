FROM python:3.12-slim

# git is required by GitPython for cloning repos at runtime
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first so Docker can cache this layer across rebuilds
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download the embedding model into the image (~80MB) so first request is fast
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"

# Application code
COPY app/ ./app/

# Persistence dirs (will be mounted as volumes by docker-compose)
RUN mkdir -p /app/chroma_db /app/cloned_repos

EXPOSE 8000

# Bind to 0.0.0.0 so other containers can reach us via the Docker network
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
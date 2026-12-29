FROM python:3.13-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 ca-certificates && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt
ENV RUNTIME_COMMIT=8999dbabae6f518ec075b91fc05e408ffce8c69a
RUN HF_HUB_DISABLE_XET=1 hf download SebastianBodza/Kartoffel-TinyVoca-Small --revision ${RUNTIME_COMMIT} --include 'src/*' --include config.json --include model.safetensors --include kartoffel_tinyvoca_v4.py --include kartoffel_tinyvoca_v6.py --include README.md --local-dir model && chmod -R a+rX model
ENV HF_HUB_OFFLINE=1
COPY server.py model_check.py models.py manager_ui.py pronunciation.py models.html ./
COPY source.json model/source.json
RUN python -c "from models import bundled; bundled()"
EXPOSE 10250
CMD ["python", "model_check.py"]

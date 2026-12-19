FROM python:3.13-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 ca-certificates && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt
ENV MODEL_VERSION=0.6
RUN HF_HUB_DISABLE_XET=1 hf download SebastianBodza/Kartoffel-TinyVoca-v${MODEL_VERSION} --revision b4eecc2dbec76c85449f85801ef22d60a6b60b71 --include 'src/*' --include config.json --include model.safetensors --include kartoffel_tinyvoca_v4.py --include kartoffel_tinyvoca_v6.py --include README.md --local-dir model && chmod -R a+rX model
ENV HF_HUB_OFFLINE=1
COPY server.py model_check.py .
EXPOSE 10250
CMD ["python", "model_check.py"]

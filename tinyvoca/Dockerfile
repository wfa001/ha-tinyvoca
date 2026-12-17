FROM python:3.13-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 ca-certificates && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt
RUN HF_HUB_DISABLE_XET=1 hf download SebastianBodza/Kartoffel-TinyVoca-v0.4 --revision 951ac56bb006e0b549ef8c0e214736c2d6c1a023 --include 'src/*' --include config.json --include model.safetensors --include kartoffel_tinyvoca_v4.py --include README.md --local-dir model && chmod -R a+rX model
ENV HF_HUB_OFFLINE=1
COPY server.py .
EXPOSE 10250
CMD ["python", "server.py"]

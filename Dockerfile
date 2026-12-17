FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY witness witness
RUN python -m pip install --no-cache-dir . && useradd --create-home witness
USER witness
WORKDIR /home/witness
ENTRYPOINT ["witness"]

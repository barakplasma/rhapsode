# syntax=docker/dockerfile:1.7
FROM node:24-bookworm-slim AS archify
# Archify v3.3.5
ADD --checksum=sha256:f9174bd4d2555aa587f2625fb1462b1b6ea2bc816ae00b08004306a9cd938e80 \
    https://codeload.github.com/tt-a1i/archify/tar.gz/9045d28304f325409b5170198633bb653fc203b9 /archify.tar.gz
RUN mkdir /opt/archify && tar -xzf /archify.tar.gz -C /opt/archify --strip-components=2 \
    archify-9045d28304f325409b5170198633bb653fc203b9/archify

FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
COPY --from=archify /usr/local/bin/node /usr/local/bin/node
COPY --from=archify /opt/archify /opt/archify
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .
# The bundled Claude Code CLI writes session state under $HOME; mount an emptyDir at /tmp in k8s.
ENV HOME=/tmp PYTHONUNBUFFERED=1
USER 65532:65532
CMD ["rhapsode"]

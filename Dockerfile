FROM python:3.12-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

# Install system deps for Playwright Chromium
RUN apt-get update && apt-get install -y --no-install-recommends \
    wget \
    gnupg \
    curl \
    fonts-noto \
    fontconfig \
    libxcomposite1 \
    libxrandr2 \
    libxdamage1 \
    libxkbcommon0 \
    libgbm1 \
    libpango-1.0-0 \
    libcairo2 \
    libasound2 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libxfixes3 \
    libx11-xcb1 \
    libnss3 \
    libnspr4 \
    libgcc-s1 \
    libstdc++6 \
    && rm -rf /var/lib/apt/lists/*

# Install Playwright browsers (Chromium)
RUN pip install playwright \
    && playwright install chromium --with-deps \
    && rm -rf /root/.cache/ms-playwright

ARG INSTALL_GIT=false
RUN if [ "$INSTALL_GIT" = "true" ]; then \
    apt-get update && apt-get install -y --no-install-recommends git; \
    fi

WORKDIR /app
COPY . /app
RUN pip --no-cache-dir install -e /app/packages/markitup[all]

ENTRYPOINT ["markitup"]

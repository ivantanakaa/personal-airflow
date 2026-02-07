FROM apache/airflow:3.1.7

USER root

# 1. Install all Linux dependencies manually
RUN apt-get update && apt-get install -y --no-install-recommends \
    libnss3 \
    libatk-bridge2.0-0 \
    libasound2 \
    libgbm1 \
    libgtk-3-0 \
    libpangocairo-1.0-0 \
    libpango-1.0-0 \
    libxss1 \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

USER airflow

# 2. Add playwright-stealth to the install list
RUN pip install --no-cache-dir playwright playwright-stealth

# 3. Install ONLY the Chromium browser
RUN playwright install chromium
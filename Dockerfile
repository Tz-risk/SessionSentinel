FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY daemon/requirements.txt ./daemon/requirements.txt
RUN pip install --no-cache-dir -r daemon/requirements.txt

COPY daemon/linux/monitor_linux.py ./daemon/linux/monitor_linux.py
COPY tests/rogue_stealer.py ./tests/rogue_stealer.py

RUN useradd --create-home --shell /bin/bash sentinel \
    && mkdir -p /home/sentinel/.config/google-chrome/Default \
    && touch /home/sentinel/.config/google-chrome/Default/Cookies \
    && chown -R sentinel:sentinel /app /home/sentinel

USER sentinel

ENTRYPOINT ["python3", "daemon/linux/monitor_linux.py"]

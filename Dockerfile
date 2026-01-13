FROM python:3.11-slim

# Create a non-root user
RUN useradd --create-home appuser
WORKDIR /home/appuser/app

COPY requirements.txt ./
RUN python -m pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

# Use unprivileged user
USER appuser

ENTRYPOINT ["python", "input.py"]
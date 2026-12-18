# Consider a multi stage build to seperate runtime
# Pin and switch build to a golden approved image
FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY . .
RUN pip install uv && uv pip install --system .

RUN useradd --create-home --uid 10001 scanner
USER 10001

CMD ["python", "src/app.py"]

FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY assistant_bot ./assistant_bot
RUN pip install --no-cache-dir .
COPY data ./data
CMD ["python", "-m", "assistant_bot.main"]

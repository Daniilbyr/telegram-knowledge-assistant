# Telegram Knowledge Assistant

Telegram-ассистент на Python и aiogram 3 с поиском по базе знаний, опциональной генерацией ответа и передачей обращения оператору.

## Возможности

- Поиск статей по словам с весами TF-IDF.
- Ответ из найденных материалов без внешней модели или через совместимый с chat completions API.
- Команда `/operator` передаёт запрос оператору. Оператор отвечает командой `/reply chat_id текст`.
- Команда `/book` запускает пошаговую запись через Booking Service API, если задан `BOOKING_API_URL`. Команда `/cancel` завершает сценарий.
- При отсутствии подходящих материалов или сбое генерации бот предлагает обратиться к оператору.
- Пример базы знаний и тесты поиска входят в репозиторий.

## Архитектура

```mermaid
flowchart LR
    T[Telegram] --> B[aiogram]
    B --> R[Поиск по базе]
    R --> K[knowledge.json]
    R --> A[Сервис ответа]
    A --> L[Опциональная модель]
    A --> B
    B --> O[Оператор]
```

## Локальный запуск

Нужен Python 3.11+ и токен бота от BotFather.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
```

Заполните `.env` и загрузите переменные окружения перед запуском. В PowerShell виртуальное окружение активируется через `.venv\Scripts\Activate.ps1`. Переменные из `.env` приложение читает из окружения, поэтому при локальном запуске задайте их в оболочке.

```bash
export BOT_TOKEN="ваш токен"
export OPERATOR_CHAT_ID="идентификатор чата оператора"
python -m assistant_bot.main
```

## Docker

```bash
docker build -t telegram-knowledge-assistant .
docker run --rm --env-file .env telegram-knowledge-assistant
```

Для генерации укажите `LLM_CHAT_URL`, `LLM_MODEL` и при необходимости `LLM_API_KEY`. Ожидается ответ API с полем `choices[0].message.content`. Без URL бот возвращает найденные статьи. Файл базы знаний задаётся через `KNOWLEDGE_PATH`.

Для записи запустите Booking Service API и укажите его адрес в `BOOKING_API_URL`. При запуске бота в контейнере адрес должен быть доступен из контейнера. Сценарии FSM хранятся в памяти процесса.

Код сервиса записи находится в [booking-service-api](https://github.com/Daniilbyr/booking-service-api).

## База знаний

В `data/knowledge.json` хранится массив объектов с полями `id`, `title`, `text`. Идентификаторы должны быть уникальны. Примерные статьи предназначены для демонстрации.

## Проверки

```bash
python -m unittest discover -s tests -v
```

Поиск лексический, поэтому склонения и синонимы без общих слов могут не находиться. Для большой базы можно заменить модуль поиска на векторный индекс.

# Telegram Knowledge Assistant

Бот на aiogram 3 ищет ответы в локальной базе знаний, передаёт обращения оператору и запускает запись через Booking Service API. Генерацию ответа можно подключить через совместимый с chat completions API.

## Сценарии

| Команда | Действие |
| --- | --- |
| `/start` | Начало диалога |
| `/operator` | Передача запроса оператору |
| `/book` | Пошаговая запись через API |
| `/cancel` | Завершение сценария записи |
| `/reply chat_id текст` | Ответ оператора клиенту |

Обычное текстовое сообщение запускает поиск по статьям. Если подходящих материалов нет или генерация недоступна, бот предлагает обратиться к оператору.

## Устройство

```mermaid
flowchart LR
    T[Telegram] --> B[aiogram]
    B --> R[Поиск по базе]
    R --> K[knowledge.json]
    R --> A[Сервис ответа]
    A --> L[Опциональная модель]
    B --> S[Booking Service API]
    B --> O[Оператор]
```

Поиск использует лексические веса TF-IDF. База `data/knowledge.json` содержит статьи с полями `id`, `title` и `text`. Идентификаторы должны быть уникальны. Примерные статьи можно заменить своими.

## Запуск

Нужен Python 3.11+ и токен Telegram-бота.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Задайте `BOT_TOKEN` и при необходимости `OPERATOR_CHAT_ID` в окружении, затем запустите

```bash
python -m assistant_bot.main
```

Для запуска в контейнере скопируйте `.env.example` в `.env`, заполните переменные и выполните

```bash
docker build -t telegram-knowledge-assistant .
docker run --rm --env-file .env telegram-knowledge-assistant
```

## Интеграции

- `BOOKING_API_URL` — адрес [Booking Service API](https://github.com/Daniilbyr/booking-service-api). Без него запись передаётся оператору.
- `LLM_CHAT_URL`, `LLM_MODEL`, `LLM_API_KEY` — параметры внешней генерации. Без URL бот возвращает найденные статьи.
- `KNOWLEDGE_PATH` — путь к файлу базы знаний.

Состояние сценария хранится в памяти процесса. Лексический поиск может пропускать синонимы и словоформы без общих слов.

## Проверки

```bash
python -m unittest discover -s tests -v
```

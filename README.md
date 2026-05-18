# Task Manager API

FastAPI приложение для управления задачами с WebSocket чатом, Docker контейнеризацией и полным покрытием тестами.

## Команды для запуска

### Локальная разработка
```bash
python -m venv .venv
source .venv/bin/activate  # или .venv\Scripts\activate на Windows
pip install -r requirements.txt
uvicorn app.main:app --reload

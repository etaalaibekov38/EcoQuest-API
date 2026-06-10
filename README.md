# EcoQuest — FastAPI Backend

Бэкенд для экологической игры EcoQuest (Бишкек).

## Структура проекта

```
ecoquest/
├── app/
│   ├── api/
│   │   ├── deps.py              # Зависимости (авторизация)
│   │   └── v1/
│   │       ├── router.py        # Главный роутер
│   │       └── endpoints/
│   │           ├── auth.py      # Регистрация / вход
│   │           ├── teams.py     # Команды
│   │           ├── zones.py     # Зоны (пиксели карты)
│   │           ├── cleanups.py  # Уборки (игровая механика)
│   │           └── leaderboard.py  # Рейтинг и статистика
│   ├── core/
│   │   ├── config.py            # Настройки приложения
│   │   └── security.py          # JWT, хэширование паролей
│   ├── db/
│   │   └── session.py           # SQLAlchemy, подключение к БД
│   ├── models/                  # SQLAlchemy-модели
│   │   ├── user.py
│   │   ├── team.py
│   │   ├── zone.py
│   │   └── cleanup.py
│   ├── schemas/                 # Pydantic-схемы (валидация)
│   │   ├── user.py
│   │   ├── team.py
│   │   └── zone.py
│   └── main.py                  # Точка входа FastAPI
├── tests/
│   └── test_api.py
├── requirements.txt
├── pytest.ini
└── .env.example
```

## Запуск в PyCharm

### 1. Создай виртуальное окружение

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 2. Установи зависимости

```bash
pip install -r requirements.txt
```

### 3. Настрой переменные окружения

```bash
cp .env.example .env
# Отредактируй .env под свои нужды
```

### 4. Запусти сервер

```bash
uvicorn app.main:app --reload
```

Или в PyCharm: создай Run Configuration:
- **Script**: `uvicorn`
- **Parameters**: `app.main:app --reload`
- **Working directory**: папка проекта

### 5. Открой документацию API

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Запуск тестов

```bash
pytest tests/ -v
```

## API Endpoints

| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/v1/auth/register` | Регистрация |
| POST | `/api/v1/auth/login` | Вход (получить токен) |
| GET  | `/api/v1/auth/me` | Текущий пользователь |
| GET  | `/api/v1/teams` | Список команд |
| POST | `/api/v1/teams` | Создать команду |
| POST | `/api/v1/teams/{id}/join` | Вступить в команду |
| POST | `/api/v1/teams/{id}/leave` | Покинуть команду |
| GET  | `/api/v1/zones` | Все зоны на карте |
| POST | `/api/v1/zones` | Добавить зону |
| POST | `/api/v1/cleanups` | Отметить уборку ✅ |
| GET  | `/api/v1/leaderboard` | Рейтинг команд |
| GET  | `/api/v1/leaderboard/stats` | Общая статистика |

## Логика очков

- **10 очков** за каждый кг мусора
- **5 очков** за каждого участника уборки
- **+500 бонусных очков** за первый очищенный пиксель (значок 🌿)

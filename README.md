# Сервис «Без Агентства» — Конструктор риелторских услуг

Веб-приложение и чат-бот в мессенджере MAX для индивидуального подбора риелторских услуг с прозрачным расчётом стоимости и мгновенным уведомлением консультанта.

## Архитектура и технологический стек

Проект построен по принципам **Чистой архитектуры (Clean Architecture)** с разделением на слои `Domain`, `Application`, `Infrastructure` и `Presentation`.

* **Backend:** Python 3.12, FastAPI, Pydantic v2, HTTPX
* **База данных и ORM:** PostgreSQL 16, SQLAlchemy 2.0 (async), Alembic
* **Frontend:** React 18, Vite, Tailwind CSS (SPA, собирается в статику и раздаётся через FastAPI)
* **Чат-бот:** Python, `maxapi` (FSM-сценарий сбора заявки в мессенджере MAX)
* **Инфраструктура:** Docker, Docker Compose (multi-stage build)

---

## Структура проекта

```text
bez-agentstva/
├── app/                     # Backend на FastAPI
│   ├── domain/              # Бизнес-сущности и правила (Order, RealtorService, DealType)
│   ├── application/         # Сценарии использования (Use Cases), DTO и протоколы
│   ├── infrastructure/      # PostgreSQL, SQLAlchemy модели, репозитории, SMTP и MAX API
│   ├── presentation/        # REST API роутеры, Pydantic-схемы, Dependency Injection
│   └── main.py              # Точка входа FastAPI и инициализация каталога услуг
├── bot/                     # Чат-бот для мессенджера MAX
│   ├── config.py            # Настройки бота
│   ├── main.py              # FSM-диалог конструктора услуг
│   ├── Dockerfile           # Сборка контейнера бота
│   └── requirements.txt
├── frontend/                # Frontend на React + Tailwind CSS
│   ├── src/
│   │   ├── App.jsx          # Одностраничный лендинг и интерактивный калькулятор
│   │   └── main.jsx
│   └── package.json
├── migrations/              # Миграции базы данных Alembic
├── docker-compose.yml       # Оркестрация контейнеров (db, web, bot)
├── Dockerfile               # Multi-stage сборка Frontend + Backend
├── requirements.txt         # Зависимости Backend
└── .env                     # Переменные окружения (не отслеживается Git)
```

---

## Быстрый запуск проекта (Docker)

### 1. Требования
Убедитесь, что на сервере или компьютере установлены **Docker** и **Docker Compose**.

### 2. Клонирование репозитория
```bash
git clone https://github.com
cd bez-agentstva
```

### 3. Настройка переменных окружения
Создайте файл `.env` в корне проекта и заполните его по шаблону:

```env
# Настройки PostgreSQL
DB_HOST=db
DB_PORT=5432
DB_USER=postgres
DB_PASS=postgres
DB_NAME=bez_agentstva

# Настройки Яндекс SMTP для отправки заявок на почту
SMTP_HOST=smtp.yandex.ru
SMTP_PORT=465
SMTP_USER=your_login@yandex.ru
SMTP_PASS=your_yandex_app_password
OWNER_EMAIL=olyaderyabina@yandex.ru

# Настройки чат-бота и уведомлений в мессенджере MAX
MAX_BOT_TOKEN=your_max_bot_token
BACKEND_URL=http://web:8000
OWNER_MAX_CHAT_ID=47602068
```

> **Примечания:**
> * `SMTP_PASS` — специальный пароль приложения, созданный в настройках безопасности Яндекс ID.
> * В `OWNER_EMAIL` и `OWNER_MAX_CHAT_ID` можно указать несколько получателей через запятую.
> * Чтобы узнать `user_id` получателя для `OWNER_MAX_CHAT_ID`, пользователь должен запустить бота в MAX и отправить команду `/admin`.

### 4. Сборка и запуск контейнеров
```bash
docker compose up --build -d
```

### 5. Применение миграций базы данных (Alembic)
При первом запуске создайте таблицы в PostgreSQL и перезапустите веб-сервер для автоматического наполнения справочника услуг:

```bash
docker compose exec web alembic upgrade head
docker compose restart web
```

---

## Доступ к сервисам после запуска

* **Веб-сайт (конструктор услуг):** `http://localhost:8000/`
* **Интерактивная документация API (Swagger):** `http://localhost:8000/docs`
* **Чат-бот MAX:** `@se1000010509_bot` (`https://max.ru`)
* **Подключение к PostgreSQL с хоста (pgAdmin / DBeaver):** `localhost:5433` (пользователь и база из `.env`)

---

## Полезные команды для управления

* **Посмотреть логи всех сервисов:**
  ```bash
  docker compose logs -f
  ```
* **Посмотреть логи конкретного сервиса (`web`, `bot` или `db`):**
  ```bash
  docker compose logs --tail=50 web
  ```
* **Перезапустить после изменения `.env` или `docker-compose.yml`:**
  ```bash
  docker compose up -d
  ```
* **Создать новую миграцию после изменения моделей SQLAlchemy:**
  ```bash
  docker compose exec web alembic revision --autogenerate -m "describe_changes"
  docker compose exec web alembic upgrade head
  ```
* **Остановить проект (данные БД сохраняются в volume `postgres_data`):**
  ```bash
  docker compose down
  ```

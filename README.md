# CourseTube: учебный видеохостинг на микросервисах

CourseTube — MVP видеохостинга для курсовой работы. Пользователи могут регистрироваться, входить в аккаунт, загружать `.mp4` видео и обложки, смотреть видео, искать по каталогу, выбирать категории, ставить лайки и писать комментарии. Администратор может управлять пользователями, удалять любые видео и модерировать комментарии.

Проект сделан как понятная учебная микросервисная система без миграций, брокеров сообщений и сложной production-инфраструктуры.

## Стек

- Backend: Python, FastAPI, SQLAlchemy, Pydantic, JWT.
- Frontend: React, React Router, чистый CSS.
- Database: PostgreSQL.
- Object storage: MinIO.
- Infrastructure: Docker, Docker Compose.

## Архитектура

```text
frontend -> api-gateway -> auth-service
                       -> video-service -> PostgreSQL + MinIO
                       -> interaction-service -> PostgreSQL
```

API Gateway — единая точка входа для frontend. React-приложение отправляет запросы только на `http://localhost:8000/api`.

## Сервисы

- `frontend` — React UI, страницы видео, входа, регистрации, загрузки, профиля и админ-панели.
- `api-gateway` — FastAPI gateway, проксирует запросы к backend-сервисам.
- `auth-service` — пользователи, регистрация, вход, JWT, роли, админское управление пользователями.
- `video-service` — видео, категории, просмотры, загрузка `.mp4` и обложек в MinIO.
- `interaction-service` — лайки, комментарии, скрытие и удаление комментариев.
- `postgres` — общая учебная БД.
- `minio` — хранение видеофайлов и обложек.

## Роли

- Гость: просмотр видео, поиск, категории, страница видео.
- Пользователь: всё гостевое, загрузка видео, обложки, удаление своих видео, лайки, комментарии, профиль.
- Администратор: всё пользовательское, удаление любых видео, управление пользователями, модерация комментариев, создание категорий.

## Структура проекта

```text
.
├── api-gateway/
├── auth-service/
│   └── app/
│       ├── core/
│       ├── database/
│       ├── models/
│       ├── routers/
│       ├── schemas/
│       ├── services/
│       └── main.py
├── video-service/
│   └── app/
│       ├── core/
│       ├── database/
│       ├── models/
│       ├── routers/
│       ├── schemas/
│       ├── services/
│       └── main.py
├── interaction-service/
│   └── app/
├── frontend/
│   └── src/
├── docker-compose.yml
├── .env.example
└── README.md
```

Backend-сервисы используют учебную MVC-структуру: `models`, `schemas`, `routers`, `services`, `database`, `core`.

## Запуск

1. Скопируйте пример окружения:

```bash
cp .env.example .env
```

2. Запустите проект:

```bash
docker compose up --build
```

3. Откройте:

- Frontend: `http://localhost:3000`
- API Gateway: `http://localhost:8000`
- MinIO Console: `http://localhost:9001`

## Тестовый администратор

Auth-service создаёт администратора при первом запуске, если такого пользователя ещё нет:

- login: `admin`
- email: `admin@example.com`
- password: `admin12345`

Значения можно изменить в `.env`.

## Переменные окружения

Основные переменные описаны в `.env.example`:

- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`
- `MINIO_ROOT_USER`, `MINIO_ROOT_PASSWORD`, `MINIO_PUBLIC_URL`
- `JWT_SECRET`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`
- `ADMIN_USERNAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`
- `VITE_API_URL`, `FRONTEND_ORIGIN`
- `MAX_VIDEO_SIZE_MB`

## Основные API через Gateway

Все запросы frontend идут через префикс `/api`.

### Auth/User

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/users/me`
- `GET /api/users`
- `DELETE /api/users/{user_id}`
- `PATCH /api/users/{user_id}/role`

### Video

- `GET /api/videos`
- `GET /api/videos?search=python&category_id=1`
- `GET /api/videos/search?q=python`
- `GET /api/videos/{video_id}`
- `POST /api/videos`
- `POST /api/videos/{video_id}/upload`
- `POST /api/videos/{video_id}/cover`
- `DELETE /api/videos/{video_id}`
- `GET /api/categories`
- `POST /api/categories`

### Interaction

- `GET /api/videos/{video_id}/likes`
- `POST /api/videos/{video_id}/like`
- `DELETE /api/videos/{video_id}/like`
- `GET /api/videos/{video_id}/comments`
- `POST /api/videos/{video_id}/comments`
- `GET /api/comments`
- `DELETE /api/comments/{comment_id}`
- `PATCH /api/comments/{comment_id}/moderate`

## Ограничения видео

- Разрешён только `.mp4`.
- Максимальный размер задаётся через `MAX_VIDEO_SIZE_MB`, по умолчанию 500 MB.
- Видео и обложки хранятся в MinIO.
- Обложка загружается отдельно.
- Автоматическая генерация обложек не реализована.

## Как проект соответствует курсовой

В проекте есть разделение на микросервисы, единый API Gateway, JWT-авторизация, роли пользователя и администратора, PostgreSQL-модели для пользователей, видео, категорий, просмотров, лайков и комментариев, хранение файлов в MinIO, React-интерфейс с маршрутизацией и Docker Compose для полного запуска системы одной командой.

Код оставлен учебным и читаемым: таблицы создаются через `Base.metadata.create_all()`, бизнес-логика вынесена в `services`, обработчики находятся в `routers`, а сложные production-компоненты вроде Kubernetes, очередей, миграций и транскодинга намеренно не добавлены.


# Microblog

Итоговый проект курса Python Advanced от Skillbox.
Microblog — backend для аналога Twitter с готовым веб интерфейсом.

## возможности

- создание и удаление собственных постов;
- загрузка медиа и прикрепление их к постам;
- подписка и отписка от других юзеров;
- лайки и удаление лайков;
- лента публикаций юзеров, на которых подписан;
- сортировка ленты по популярности;
- просмотр своего и чужих профилей;
- идентификация юзера по заголовку `api-key`;

## стек

- python 3.12
- fastAPI и Pydantic
- SQLAlchemy (async)
- postgresql 17
- alembic
- docker/docker compose
- pytest (19 шт.)
- фронт - материалы от skillbox

## Запуск через docker compose

### 1 - клонирование репозитория

```bash
git clone https://github.com/theradiotimes/Microblog.git
cd Microblog
```

### 2 - настройка окружения

создаем .env в корне:

```dotenv
POSTGRES_PASSWORD=your_local_database_password
```

(используйте собственный пароль postgres!!)

### 3 - запуск

```bash
docker compose up -d --build
```

при запуске postgres создаст базу данных, alembic применит миграции затем запустится fastapi

после запуска проект будет доступен локально на адресах:

- веб интерфейс: http://127.0.0.1:8000/
- swagger (документация): http://127.0.0.1:8000/docs
- openapi: http://127.0.0.1:8000/openapi.json

### 4 - юзеры и API ключи

по ТЗ регистрация пользователей не реализована: цитата, "предполагается, что пользователи уже существуют"

для ручного создания демонстрационных пользователей можно сделать:

```bash
docker compose exec db psql -U microblog -d microblog -c "INSERT INTO users (name, api_key) VALUES ('имя_первого_юзера', 'test'), ('имя_второго_юзера', 'ключ_второго_юзера');"
```

почему первый юзер с ключем `test`? в браузере фронт по умолчанию использует ключ `test`;
демонстрационный ключ НЕ предполагается для использования в продакшене

### 5 - остановка

```bash
docker compose down
```

postgres данные и загруженные медиа хранятся в docker-томах

## основные маршруты по эндпоинтам

| метод | URL | описание |
|---|---|---|
| POST | `/api/tweets` | создание поста |
| DELETE | `/api/tweets/{id}` | удаление своего поста |
| GET | `/api/tweets` | загрузка ленты |
| POST | `/api/medias` | загрузка медиа |
| POST | `/api/tweets/{id}/likes` | поставить лайк |
| DELETE | `/api/tweets/{id}/likes` | убрать лайк |
| POST | `/api/users/{id}/follow` | подписаться |
| DELETE | `/api/users/{id}/follow` | отписаться |
| GET | `/api/users/me` | профиль нынешнего юзера |
| GET | `/api/users/{id}` | профиль другого пользователя |

для api-call нужно передать заголовок `api-key`

## тесты

для локального прогона тестов нужна тестовая база postgres..

для этого нужно сделать тестовую базу:

```bash
docker compose exec db psql -U microblog -d postgres -c "CREATE DATABASE microblog_test OWNER microblog;"
```
в .env указать переменные

```dotenv
POSTGRES_PASSWORD=ваш_пароль
DATABASE_URL=postgresql+asyncpg://microblog:ваш_пароль@localhost:5432/microblog
```

установить зависимости:

```bash
uv sync
```

запустить тесты:

```bash
uv run pytest -q
```

доп. проверки (линтеры, mypy):

```bash
uv run mypy app/
uv run black --check app tests
uv run isort --check-only app tests
uv run flake8 app tests
```

## деплой

для серверного развертывания предусмотрен `compose.prod.yml`:
он убирает из общего доступа порт postgres на хосте. fastapi доступен на локалхост (127.0.0.1:8000) и может обрабатывать запросы через nginx

```bash
docker compose -f compose.yml -f compose.prod.yml up -d --build
```
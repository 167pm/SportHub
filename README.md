# SportHub 2.0

Веб-система контроля качества сервиса и оценки компетентности сотрудников спортивных клубов (ВСККСОК). Программный прототип к выпускной квалификационной работе, РАНХиГС, направление 09.03.03 «Прикладная информатика», профиль «Веб-разработка».

Автор: Греков Герман Эдуардович.

## Возможности

- оценка сотрудников по взвешенным критериям, индекс компетентности и рейтинг;
- публичная форма отзыва для посетителей: `/survey/{slug}`, без регистрации;
- показатели CSAT, NPS и средний балл с фильтрами по филиалу и периоду;
- выгрузка рейтинга в CSV;
- роли `admin`, `manager`, `viewer` и ограничение доступа по филиалу.

## Стек

React, TypeScript, Vite, ECharts · FastAPI, Pydantic, SQLAlchemy, Alembic · PostgreSQL 16 · Docker Compose, Nginx · pytest, GitHub Actions

![Диаграмма компонентов](docs/images/components.png)

## Запуск в Docker

```bash
cp .env.example .env    # заполните все три значения
docker compose up --build -d
```

Интерфейс: http://localhost:8080, документация API: http://localhost:8080/docs.
Демо-пользователи: `admin`, `manager`, `viewer`; пароль – значение `DEMO_PASSWORD`.

## Запуск без Docker

Сервер (Python 3.12, база SQLite):

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export JWT_SECRET=$(openssl rand -hex 32) DEMO_PASSWORD=<пароль от 12 символов>
alembic upgrade head && python -m app.seed
uvicorn app.main:app --reload
```

Клиент (Node.js 22), в другом терминале:

```bash
cd frontend
npm install
npm run dev
```

## Тесты

```bash
cd backend
PYTHONPATH=. pytest -q
```

## Структура

```
backend/app        API, модели, расчет показателей, демо-данные
backend/alembic    миграции
backend/tests      автоматические тесты
frontend/src       клиентское приложение
docs/images        диаграммы IDEF0, UML и модель БД
docs/sql           схема БД и примеры запросов
```

## Ограничения прототипа

Демонстрационные данные вымышлены. Для промышленной эксплуатации нужны HTTPS, ограничение частоты запросов, защита от повторных отзывов и резервное копирование. Команда `alembic downgrade base` удаляет все данные.

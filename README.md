# PingTower v.1.1

#### Сервис круглосуточного мониторинга доступности сайтов и мгновенного предупреждения о сбоях.  
#### Помогает бизнесу не терять клиентов за счёт своевременного обнаружения проблем.
#### Реал-тайм обновления через WebSocket. В комплекте: Docker Compose для dev и Kubernetes-манифесты для prod.

---

## 🚀 Возможности

- Планировщик проверки веб-ресурсов (HTTP/HTTPS ping)
- Хранилище результатов в **ClickHouse**
- Очередь заданий через **Redis**
- REST API (**FastAPI**)
- Веб-дашборд для визуализации состояния сервисов
- Уведомления о сбоях

---

## 🛠 Технологии

- **Python 3.12**
- **FastAPI + Uvicorn**
- **Celery + Redis**
- **ClickHouse**
- **PostgreSQL** (для пользователей/настроек)
- **Docker + Docker Compose**

---

## 📦 Установка и запуск

### 1. Клонирование репозитория
```bash
git clone https://github.com/Dewr01/PingTower.git
cd ping-tower
```

### 2. Настройка окружения
Скопируйте пример файла переменных окружения и при необходимости измените:
```bash
cp .env.example .env
```

### 3. Сборка и запуск через Docker
```bash
docker compose up -d --build
```

### 4. Проверка
- API: http://localhost:8080/docs (Swagger UI)
- Дашборд: http://localhost:8080/

---

## ⚙️ Переменные окружения

Основные настройки (см. `.env.example`):

| Переменная             | Значение по умолчанию | Описание |
|-------------------------|-----------------------|----------|
| `POSTGRES_USER`         | `pingtower`           | Пользователь PostgreSQL |
| `POSTGRES_PASSWORD`     | `pingtower`           | Пароль PostgreSQL |
| `POSTGRES_DB`           | `pingtower`           | Имя БД PostgreSQL |
| `CLICKHOUSE_HOST`       | `clickhouse`          | Хост ClickHouse |
| `CLICKHOUSE_PORT`       | `9000`                | Порт ClickHouse |
| `CLICKHOUSE_USER`       | `default`             | Пользователь ClickHouse |
| `CLICKHOUSE_PASSWORD`   | *(пусто)*             | Пароль ClickHouse |
| `REDIS_HOST`            | `redis`               | Хост Redis |

---

## 👩‍💻 Разработка

### Локальный запуск (без Docker)
```bash
python -m venv .venv
source .venv/bin/activate   # или .venv\Scripts\activate в Windows
pip install -r requirements.txt
uvicorn backend.app.main:app --reload
```

## Получите токен (через /docs или curl):

```bash
curl -X POST http://localhost:8080/api/auth/token -H 'Content-Type: application/x-www-form-urlencoded' -d 'username=admin@pingtower.local&password=admin'
```

## Список заданий по ID :

```bash
curl -X GET http://localhost:8080/api/endpoints -H "Authorization: Bearer <ваш token>"
```
---

## 📊 Архитектура

```
+------------+       +-------------+       +------------+
|   Client   | <---> | FastAPI API | <---> | PostgreSQL |
+------------+       +-------------+       +------------+
                          |
                          v
                   +-------------+
                   |   Celery    |
                   +-------------+
                          |
                +---------+---------+
                |                   |
        +---------------+   +---------------+
        |   Redis       |   |  ClickHouse   |
        +---------------+   +---------------+
```

---

## Примечания по PING
Для ICMP требуется CAP_NET_RAW. В docker-compose для воркера включена capability. В Kubernetes — `securityContext.capabilities.add: ["NET_RAW"]`.

---

## Тесты
```bash
docker-compose exec api pytest -q
```

---
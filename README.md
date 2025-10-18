# E-commerce API (Django REST Framework)

This project implements an advanced e-commerce API with JWT authentication, product/category management, order processing, Redis caching, pagination & filtering, and real-time notifications using Django Channels.

## Quick start (without docker)
1. Create a virtualenv and activate it:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Create `.env` file with:
   ```env
   SECRET_KEY=your-secret-key
   DEBUG=True
   DB_NAME=yourdb
   DB_USER=youruser
   DB_PASSWORD=yourpass
   DB_HOST=localhost
   DB_PORT=5432
   REDIS_HOST=localhost
   REDIS_PORT=6379
   ```
3. Run migrations:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```
4. Run Redis & Postgres (locally or via Docker). Then run server:
   ```bash
   python manage.py runserver
   ```
5. For WebSockets in development the default runserver works with Channels installed.

## Endpoints (high level)
- `/api/auth/register/` — register
- `/api/auth/token/` — obtain token (SimpleJWT)
- `/api/auth/token/refresh/` — refresh token
- `/api/auth/profile/` — view/update profile
- `/api/products/` — list & filter products
- `/api/products/<id>/` — retrieve product
- `/api/products/categories/` — categories
- `/api/orders/` — place order and view orders

## WebSocket (notifications)
- Connect to `ws://<host>/ws/orders/?token=<access_token>` to receive order status updates.

## Docker
A simple `docker-compose.yml` is included to run Postgres and Redis for development.

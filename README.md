# MalloTally

A blank Django project with a Dockerized development environment featuring PostgreSQL, MinIO (S3-compatible), and Nginx for static file serving. All environment variables are centralized in `.env` and data persists locally in `project_data/`.

---

## Setup

1. **Start containers**

```bash
docker compose up -d
```

2. **Generate a Django secret key**

```bash
docker compose exec web python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copy the output and set `SECRET_KEY="your-generated-key"` in `.env` (use quotes if needed).

3. **Run migrations**

```bash
docker compose exec web python manage.py makemigrations
docker compose exec web python manage.py migrate
```

4. **Create a superuser**

```bash
docker compose exec web python manage.py createsuperuser
```

Follow prompts to set username, email, and password.

5. **Generate static content**
```bash
docker compose exec web python manage.py collectstatic --noinput
```

6. **Seed data**
```bash
docker compose exec web python manage.py seed_inventory_types
docker compose exec web python manage.py seed_test_inventory
docker compose exec web python manage.py seed_test_customers
docker compose exec web python manage.py seed_test_orders
```

---

## Development

- Edit code directly on your host — changes sync automatically.  
- Restart the `web` container only when modifying:

  - `settings.py` or other configuration files  
  - Installing new Python packages  

```bash
docker compose restart web
```

- Access the app at [http://localhost:8000](http://localhost:8000)  
- Access admin at [http://localhost:8000/admin](http://localhost:8000/admin)

---

## Tests

Run the full test suite:

```bash
docker compose exec web python manage.py test
```

Run a single app's tests (example: orders):

```bash
docker compose exec web python manage.py test order.tests
```

---

## Reset Environment

To completely reset (removes database + MinIO storage + static files):

```bash
docker compose down
rm -rf project_data
```

---

## Docker/Nginx Notes

```yaml
nginx:
    image: nginx:latest
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro
      - ./project_data/static:/app/project_data/static:ro
    depends_on:
      - web
```

- Nginx container serves static content from `project_data/static`  
- Web container runs Django via Gunicorn (production-ready)  
- Database persists in `project_data`  

---

This setup ensures your development environment matches production closely while keeping the workflow simple.

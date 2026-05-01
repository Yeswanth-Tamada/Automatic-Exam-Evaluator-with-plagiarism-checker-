# AI Eval System

Full-stack AI evaluation app with a FastAPI backend, Celery background workers, PostgreSQL, Redis, OCR, plagiarism detection, and a Vite React frontend.

## Prerequisites

Install these first:

- Python 3.10 or newer
- Node.js 18 or newer
- Docker Desktop
- Poppler
- Google Cloud Vision service account JSON file
- OpenRouter API key

## 1. Start PostgreSQL and Redis with Docker

From any terminal:

```powershell
docker run --name eval-postgres -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=asdf -e POSTGRES_DB=eval_db -p 5432:5432 -d postgres:16
docker run --name eval-redis -p 6379:6379 -d redis:7
```

If the containers already exist, start them instead:

```powershell
docker start eval-postgres
docker start eval-redis
```

## 2. Install Poppler

Poppler is needed by `pdf2image` when PDFs are processed.

On Windows with Chocolatey:

```powershell
choco install poppler
```

On Windows with Scoop:

```powershell
scoop install poppler
```

If you install Poppler manually, add the Poppler `bin` folder to your `PATH`, then restart the terminal.

Check it:

```powershell
pdftoppm -h
```

## 3. Set up the backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create `backend/.env`:

```env
DATABASE_URL=postgresql+asyncpg://postgres:asdf@localhost:5432/eval_db
SECRET_KEY=change-this-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REDIS_URL=redis://localhost:6379/0
GOOGLE_APPLICATION_CREDENTIALS=C:\path\to\google-service-account.json
OPENROUTER_API_KEY=your-openrouter-api-key
OPENROUTER_MODEL=deepseek/deepseek-chat
OPENROUTER_TIMEOUT=300
STORAGE_BASE_PATH=./storage
```

Run database migrations:

```powershell
alembic upgrade head
```

Seed the default teacher user:

```powershell
python seed.py
```

Seeded login:

- Email: `teacher@example.com`
- Password: `password123`

## 4. Run the backend API

In `backend` with the virtual environment activated:

```powershell
python main.py
```

The API runs at:

```text
http://localhost:8000
```

Health check:

```text
http://localhost:8000/health
```

## 5. Run Celery

Open a second terminal:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
celery -A app.workers.celery_app:celery_app worker --loglevel=info --pool=solo
```

`--pool=solo` is recommended on Windows. On Linux or macOS, this also works:

```bash
celery -A app.workers.celery_app:celery_app worker --loglevel=info
```

## 6. Set up and run the frontend

Open a third terminal:

```powershell
cd frontend
npm install
npm run dev
```

The frontend runs at:

```text
http://localhost:5173
```

The frontend uses `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

## Normal startup order

Use this order when starting the app again:

1. Start Docker Desktop.
2. Start PostgreSQL and Redis:

   ```powershell
   docker start eval-postgres
   docker start eval-redis
   ```

3. Start backend API:

   ```powershell
   cd backend
   .\.venv\Scripts\Activate.ps1
   python main.py
   ```

4. Start Celery worker:

   ```powershell
   cd backend
   .\.venv\Scripts\Activate.ps1
   celery -A app.workers.celery_app:celery_app worker --loglevel=info --pool=solo
   ```

5. Start frontend:

   ```powershell
   cd frontend
   npm run dev
   ```

## Useful commands

Check Docker containers:

```powershell
docker ps
```

Check registered Celery tasks:

```powershell
celery -A app.workers.celery_app:celery_app inspect registered
```

Re-run migrations:

```powershell
cd backend
alembic upgrade head
```

Re-seed teacher account:

```powershell
cd backend
python seed.py
```

Build frontend:

```powershell
cd frontend
npm run build
```

## Troubleshooting

If `alembic upgrade head` cannot connect, make sure PostgreSQL is running and `DATABASE_URL` points to the same username, password, database, host, and port used by Docker.

If Celery does not receive tasks, make sure Redis is running and `REDIS_URL=redis://localhost:6379/0`.

If PDF OCR fails with a Poppler error, confirm `pdftoppm -h` works in the same terminal where the backend or Celery is running.

If Google Vision fails, confirm `GOOGLE_APPLICATION_CREDENTIALS` points to a real service account JSON file.

If answer structuring or evaluation fails, confirm `OPENROUTER_API_KEY` is set correctly.

# Phase 1 — Foundation & Config Reference

This document outlines the design, files, and step-by-step instructions for Phase 1. Keep this open as you build or review.

## Objective
Bootstrap the FastAPI project, setup Pydantic validation for settings, establish the ASGI lifespan, define global exception handling with structured JSON envelopes, configure CORS, and prepare the dockerized database and caching services.

---

## 📋 Requirements

### User Stories
- **As a developer**, I want the app to fail fast on startup if any required configuration (DB URL, secret key) is missing, so I never deploy a misconfigured service.
- **As an API consumer**, I want every error response to follow a consistent JSON envelope format, so I can write one error handler in my frontend.
- **As a DevOps engineer**, I want a `/health` endpoint that confirms the service is alive, so I can wire up container health checks.
- **As a frontend developer**, I want CORS properly configured so my browser-based app can call the API without cross-origin errors.

### Acceptance Criteria
- [ ] Running `uv run uvicorn app.main:app` boots the server without errors
- [ ] `GET /health` returns `200 OK` with `{"status": "ok", "environment": "dev"}`
- [ ] `GET /docs` renders the Swagger UI with the title "TaskFlow API"
- [ ] Removing `DATABASE_URL` from `.env.dev` causes the app to crash on startup with a clear Pydantic validation error (not a silent fallback)
- [ ] `GET /nonexistent` returns `{"error": {"code": "HTTP_404", "message": "Not Found", "request_id": "...", "details": {}}}`
- [ ] `POST /health` with an invalid JSON body returns a `422` with field-level validation details in the error envelope
- [ ] An unhandled exception in a route returns `{"error": {"code": "INTERNAL_SERVER_ERROR", ...}}` — never a raw stack trace
- [ ] `docker-compose up -d` brings up PostgreSQL 16, Redis 7, and the app container successfully

### API Surface After This Phase

| Method | Endpoint | Auth | Response |
|--------|----------|------|----------|
| GET | `/health` | None | `{"status": "ok", "environment": "dev"}` |
| GET | `/docs` | None | Swagger UI (disabled in prod) |
| GET | `/redoc` | None | ReDoc UI (disabled in prod) |

---

## Checklist

- [x] Run `uv init --app taskflow-api` and configure `pyproject.toml`
- [x] Add dependencies: `fastapi`, `uvicorn[standard]`, `pydantic-settings`
- [x] Scaffold the project directories with empty `__init__.py` files
- [x] Create `app/core/config.py` using `pydantic-settings`
- [x] Create `app/core/exceptions.py` for global JSON response error envelopes
- [x] Create `app/main.py` with Lifespan context manager, CORS middleware, and `/health` route
- [x] Create `.env.example`, `.env.dev`
- [x] Create `Dockerfile` and `docker-compose.yml`
- [x] Boot stack via `docker-compose up -d --build`
- [x] Verify health status via `GET /health` and access `GET /docs`

---

## Detailed Implementation Steps

### 1. Initializing Environment
Using `uv`, run the following commands:
```bash
uv init --app taskflow-api
uv add fastapi "uvicorn[standard]" pydantic-settings
```

This creates a virtual environment `.venv` and adds dependencies to your `pyproject.toml`.

### 2. Scaffold Directories
Create the directory structure to match the layered architecture:
```bash
mkdir -p app/api/v1/routes app/core app/db/models app/schemas app/services app/repositories
touch app/__init__.py app/main.py app/api/__init__.py app/api/deps.py app/api/v1/__init__.py app/api/v1/router.py app/api/v1/routes/__init__.py app/api/v1/routes/auth.py app/api/v1/routes/users.py app/core/__init__.py app/core/config.py app/core/exceptions.py app/core/middleware.py app/core/responses.py app/db/__init__.py app/db/session.py app/db/models/__init__.py app/schemas/__init__.py app/services/__init__.py app/repositories/__init__.py
```

### 3. Config Setup (`app/core/config.py`)
Reads configurations from environment variables or a `.env.dev` file. Settings are validated instantly upon import at application startup.

```python
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env.dev",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    PROJECT_NAME: str = "TaskFlow API"
    ENVIRONMENT: Literal["dev", "test", "prod"] = "dev"
    DEBUG: bool = True
    
    # DB & Cache URLs
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@db:5432/taskflow"
    REDIS_URL: str = "redis://redis:6379/0"
    
    SECRET_KEY: str = "supersecretkeyhere"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

settings = Settings()
```

### 4. Custom Error Handling (`app/core/exceptions.py`)
Ensures all errors returned by the API conform to the standardized format:
`{"error": {"code": "ERROR_CODE", "message": "Human readable message", "request_id": "...", "details": {...}}}`

```python
import uuid
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", str(uuid.uuid4()))

async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": f"HTTP_{exc.status_code}",
                "message": exc.detail,
                "request_id": get_request_id(request),
                "details": {}
            }
        }
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    errors = {}
    for error in exc.errors():
        # Clean path location e.g. body -> name
        loc = " -> ".join(str(x) for x in error["loc"][1:])
        errors[loc or "body"] = error["msg"]
        
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid request payload.",
                "request_id": get_request_id(request),
                "details": errors
            }
        }
    )

async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    # Log tracebacks in loggers (configured in Phase 12)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred.",
                "request_id": get_request_id(request),
                "details": {}
            }
        }
    )

def setup_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, global_exception_handler)
```

### 5. App Entrypoint (`app/main.py`)
```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.exceptions import setup_exception_handlers

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup tasks
    print(f"Starting TaskFlow API in {settings.ENVIRONMENT} mode...")
    yield
    # Shutdown tasks
    print("Shutting down TaskFlow API...")

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.PROJECT_NAME,
        lifespan=lifespan,
        docs_url="/docs" if settings.ENVIRONMENT != "prod" else None,
        redoc_url="/redoc" if settings.ENVIRONMENT != "prod" else None,
    )
    
    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if settings.ENVIRONMENT == "dev" else [],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    setup_exception_handlers(app)
    
    @app.get("/health")
    async def health_check():
        return {"status": "ok", "environment": settings.ENVIRONMENT}
        
    return app

app = create_app()
```

### 6. Container Setup (`Dockerfile` & `docker-compose.yml`)

#### `Dockerfile`
```dockerfile
FROM python:3.12-slim-bookworm
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvbin/uv

WORKDIR /workspace
COPY pyproject.toml uv.lock ./
RUN /uvbin/uv sync --frozen --no-cache

COPY app/ ./app/
ENV PATH="/workspace/.venv/bin:$PATH"

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### `docker-compose.yml`
```yaml
version: '3.8'

services:
  db:
    image: postgres:16-alpine
    container_name: taskflow_db
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: taskflow
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    container_name: taskflow_redis
    ports:
      - "6379:6379"

  app:
    build: .
    container_name: taskflow_app
    ports:
      - "8000:8000"
    environment:
      - ENVIRONMENT=dev
      - DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/taskflow
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis
    volumes:
      - .:/workspace

volumes:
  postgres_data:
```

---

## Verification Tasks

1. Run `docker-compose up -d --build` to launch database, caching, and server.
2. Visit `http://localhost:8000/health` to confirm the response payload.
3. Visit `http://localhost:8000/docs` to check Swagger specification generation.
4. Try reading `http://localhost:8000/non-existent` and verify the custom JSON HTTP response structure:
   ```json
   {
     "error": {
       "code": "HTTP_404",
       "message": "Not Found",
       "details": {}
     }
   }
   ```

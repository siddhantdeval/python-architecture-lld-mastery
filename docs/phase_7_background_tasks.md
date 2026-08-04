# Phase 7 — Background Tasks (Progressive)

> This phase is split intentionally: start with the simple built-in tool, feel its limits, then upgrade to Celery.

---

## Part A: FastAPI Built-in BackgroundTasks

### Objective
Use FastAPI's in-process `BackgroundTasks` for lightweight fire-and-forget work (like sending a notification stub after task assignment).

### 📋 Requirements

#### User Stories
- **As a task assignee**, I want to receive a notification (email stub) when a task is assigned to me, without the API response being delayed by the notification logic.

#### Acceptance Criteria
- [ ] When a task is assigned via `PATCH /api/v1/tasks/{id}`, a background function logs `[EMAIL STUB] Task '{title}' assigned to {email}`
- [ ] The API response returns immediately — the background task runs after the response is sent
- [ ] If the background task fails, the API response is still `200 OK` (fire-and-forget)

---

## Part B: Celery + Redis (Production-Grade)

### Objective
Replace the built-in BackgroundTasks with a distributed task queue (Celery + Redis) that supports retries, scheduling, and survives server restarts.

### 📋 Requirements

#### User Stories
- **As a task assignee**, I want my email notification to retry if it fails (e.g., email service is temporarily down), so I eventually receive it.
- **As a system**, I want activity log entries written asynchronously, so they don't slow down the main API response.
- **As an ops engineer**, I want stale notifications automatically cleaned up every night, so the database doesn't grow unbounded.
- **As a developer**, I want Celery workers running as a separate Docker service, so a worker crash doesn't take down the API.

#### Acceptance Criteria
- [ ] `send_task_assignment_email.delay(email, title)` dispatches a task to the Celery worker via Redis
- [ ] The Celery worker logs the email stub and records success in the result backend
- [ ] If the task raises an exception, it retries up to 3 times with a 5-second backoff
- [ ] After 3 failed retries, the error is stored in the Redis result backend and inspectable
- [ ] `create_activity_log.delay(action, entity_type, entity_id, user_id, changes)` writes an audit log entry
- [ ] Celery Beat runs `expire_old_notifications` at midnight daily — deletes notifications older than 30 days
- [ ] `docker-compose up` starts `celery-worker` and `celery-beat` alongside the app
- [ ] Restarting the app container does NOT kill in-flight Celery tasks (they run in separate workers)

---

## 🧠 Concepts
FastAPI `BackgroundTasks` (in-process, no retry) · Celery distributed task queue · Redis as message broker · `autoretry_for` + `max_retries` · Celery Beat periodic tasks · Async-in-Celery (`asyncio.run()`) · At-least-once delivery · Idempotency

## ✅ Checklist

### Phase 7A
- [ ] Add `BackgroundTasks` parameter to the task assignment route
- [ ] Implement `send_email_stub()` — just `print()` for now
- [ ] Verify the response returns before the background function runs

### Phase 7B
- [ ] Add dependencies: `celery[redis]`
- [ ] Configure `workers/celery_app.py` with Redis broker
- [ ] Implement `send_task_assignment_email` task with retry logic
- [ ] Implement `create_activity_log` task
- [ ] Setup Celery Beat schedule for `expire_old_notifications`
- [ ] Add `celery-worker` and `celery-beat` to `docker-compose.yml`
- [ ] Replace `BackgroundTasks.add_task(...)` with `task.delay(...)`

## 📍 Stop Points

### 7.A — BackgroundTasks Check
- [ ] What happens to a BackgroundTask if the server restarts mid-execution?
- [ ] Can 100 CPU-heavy BackgroundTasks run simultaneously? What breaks?
- [ ] When is `BackgroundTasks` sufficient? When do you need Celery?

### 7.B — Celery Architecture Check
- [ ] Draw: FastAPI → `.delay()` → Redis → Celery Worker → Result
- [ ] What is "at-least-once delivery"? What bugs can non-idempotent tasks cause?
- [ ] A task fails after 3 retries — where is the error? How to inspect?
- [ ] Why can't you `await` async SQLAlchemy inside a sync Celery task?

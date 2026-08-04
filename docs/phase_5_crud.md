# Phase 5 — Core CRUD + Repository Pattern

## Objective
Build the full CRUD API for Tasks, Projects, and Users using a layered architecture (Route → Service → Repository). Implement pagination, filtering, sorting, and transaction management. This phase delivers the core product functionality.

---

## 📋 Requirements

### User Stories
- **As a project member**, I want to create tasks with a title, description, priority, due date, and assignee, so my team can track work.
- **As a project member**, I want to list tasks filtered by status, priority, assignee, and due date, so I can find what I need quickly.
- **As a project member**, I want to sort task lists by due date, priority, or creation date, so I can prioritize my work.
- **As a project member**, I want to update a task's status (e.g., mark as done), so the team sees progress.
- **As a project admin**, I want to delete a task (soft delete), so it disappears from lists but is recoverable if needed.
- **As a frontend developer**, I want paginated responses with total count, so I can render pagination controls.
- **As an API consumer**, I want partial updates via PATCH (not PUT), so I can change one field without sending the entire object.

### Acceptance Criteria
- [ ] `POST /api/v1/tasks` creates a task and returns `201` with the full task response
- [ ] `GET /api/v1/tasks` returns a paginated list: `{ data: [...], meta: { page, total, limit, offset } }`
- [ ] `GET /api/v1/tasks?status=in_progress&priority=high` returns only matching tasks
- [ ] `GET /api/v1/tasks?sort_by=due_date&order=asc` returns tasks sorted correctly
- [ ] `GET /api/v1/tasks?limit=10&offset=20` returns the correct page of results
- [ ] `GET /api/v1/tasks/{id}` returns `200` for an existing task, `404` if not found or soft-deleted
- [ ] `PATCH /api/v1/tasks/{id}` updates only the provided fields
- [ ] `DELETE /api/v1/tasks/{id}` sets `deleted_at` (soft delete), does not remove the row
- [ ] A deleted task no longer appears in `GET /api/v1/tasks` listing
- [ ] All task queries are scoped to the current user's `org_id` (from JWT)
- [ ] Creating a task with a non-existent `project_id` returns `404`
- [ ] Assigning a task to a user who is not a project member returns `400`
- [ ] If an exception occurs mid-creation, the DB transaction rolls back (no partial writes)

### API Surface After This Phase

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/v1/tasks` | Bearer | List tasks (paginated, filterable, sortable) |
| POST | `/api/v1/tasks` | Bearer | Create a task |
| GET | `/api/v1/tasks/{id}` | Bearer | Get task by ID |
| PATCH | `/api/v1/tasks/{id}` | Bearer | Partial update |
| DELETE | `/api/v1/tasks/{id}` | Bearer | Soft delete |
| GET | `/api/v1/projects` | Bearer | List projects |
| POST | `/api/v1/projects` | Bearer | Create project |
| GET | `/api/v1/projects/{id}` | Bearer | Get project by ID |
| PATCH | `/api/v1/projects/{id}` | Bearer | Update project |

---

## 🧠 Concepts
Repository pattern · Service layer · Dependency injection chains · Pagination (offset + cursor) · Query filtering · Sorting · DB transactions (`async with session.begin()`) · Soft delete enforcement

## ✅ Checklist

- [ ] Implement `BaseRepository[T]` with generic CRUD methods in `repositories/base.py`
- [ ] Implement `TaskRepository`, `ProjectRepository`, `UserRepository`
- [ ] Implement `TaskService`, `ProjectService` with business logic
- [ ] Wire all routes through the v1 router
- [ ] Implement pagination, filtering, and sorting query parameters
- [ ] Add DB transaction management with auto-rollback on exception
- [ ] Write integration tests for all CRUD endpoints

## 📍 Stop Point 5.A — Architecture Check

- [ ] What is the single responsibility of a Repository? What does it NOT do?
- [ ] Trace `org_id` from JWT claim → route → service → repository → SQL query
- [ ] Write the exact SQL that `soft_delete()` generates
- [ ] What happens to the transaction if an exception occurs inside `async with session.begin()`?

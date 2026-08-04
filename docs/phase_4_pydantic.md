# Phase 4 — Pydantic v2 Deep Dive + Schemas

## Objective
Define the full schema layer using Pydantic v2 — separate Request and Response models for every entity, standardized generic response wrappers, and rich validation rules. This phase ensures the API has a consistent, documented, and type-safe contract.

---

## 📋 Requirements

### User Stories
- **As a frontend developer**, I want every API response to follow the same envelope shape (`data`, `meta`, `error`), so I can build one generic API client.
- **As an API consumer**, I want clear validation error messages telling me *which field* failed and *why*, so I can fix my request without guessing.
- **As a developer**, I want Request and Response schemas separated, so I never accidentally expose password hashes or internal system fields in API responses.
- **As a team lead**, I want Swagger UI to show realistic example payloads for every endpoint, so new developers can onboard by reading the auto-generated docs.

### Acceptance Criteria
- [ ] Every entity has separate `*CreateRequest`, `*UpdateRequest`, and `*Response` schemas
- [ ] `TaskCreateRequest` validates: title 3–100 chars, due_date must be in the future, if priority is CRITICAL then description is required
- [ ] `TaskResponse` includes a `computed_field` `is_overdue: bool` derived from `due_date`
- [ ] `TaskResponse` uses `from_attributes=True` and correctly serializes SQLAlchemy ORM objects
- [ ] `PaginatedResponse[TaskResponse]` wraps list endpoints with `{ data: [...], meta: { page, total, limit, offset } }`
- [ ] `ErrorResponse` matches the standard envelope: `{ error: { code, message, details } }`
- [ ] All schemas have `json_schema_extra` with realistic examples visible in Swagger UI
- [ ] No schema uses Pydantic v1 API (`@validator`, `class Config`, `.dict()`, `orm_mode`)

### Schema Surface After This Phase

| Schema | Type | Key Validations |
|--------|------|-----------------|
| `TaskCreateRequest` | Request | title length, future due_date, conditional description |
| `TaskUpdateRequest` | Request | All fields optional (partial update) |
| `TaskResponse` | Response | `is_overdue` computed field, `from_attributes=True` |
| `ProjectCreateRequest` | Request | name 2–100 chars, optional description |
| `ProjectResponse` | Response | includes member count |
| `UserResponse` | Response | Never exposes `hashed_password` |
| `CommentCreateRequest` | Request | body 1–2000 chars |
| `DataResponse[T]` | Wrapper | `{ data: T, meta: null }` |
| `PaginatedResponse[T]` | Wrapper | `{ data: [T], meta: { page, total, limit, offset } }` |
| `ErrorResponse` | Wrapper | `{ error: { code, message, details } }` |

---

## 🧠 Concepts
Pydantic v2 API (`ConfigDict`, `field_validator`, `model_validator`, `computed_field`, `model_dump`) · `from_attributes=True` for ORM compat · Generic response wrappers · `json_schema_extra` for Swagger examples

## ✅ Checklist

- [ ] Define all schema pairs in `app/schemas/`
- [ ] Implement `@field_validator` for field-level rules (title length, date validation)
- [ ] Implement `@model_validator(mode="after")` for cross-field rules (priority + description)
- [ ] Implement `@computed_field` for derived fields (`is_overdue`)
- [ ] Build `DataResponse[T]`, `PaginatedResponse[T]`, `ErrorResponse` in `schemas/common.py`
- [ ] Add `json_schema_extra` examples to all schemas
- [ ] Write pytest tests for all validation rules (ensure invalid input is rejected)

## 📍 Stop Point 4.A — Pydantic v2 Check

- [ ] How do you validate `end_date > start_date` in Pydantic v2?
- [ ] What does `from_attributes=True` do? Why is it needed for ORM objects?
- [ ] Why separate Request and Response schemas? What goes wrong with one schema?
- [ ] What does `model_dump(mode="json")` do differently from `model_dump()`?

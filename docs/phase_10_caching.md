# Phase 10 — Caching & Rate Limiting

## Objective
Reduce database load on read-heavy endpoints with Redis caching, and protect the API from abuse with per-user rate limiting using a Redis sliding window.

---

## 📋 Requirements

### User Stories
- **As a frontend developer**, I want project listings to load fast even under high traffic, since they rarely change but are requested on every page load.
- **As a developer**, I want stale cache automatically cleared when the underlying data changes, so users never see outdated information for long.
- **As an API consumer**, I want clear feedback when I'm rate-limited — including when I can retry — so I can back off gracefully.
- **As an ops engineer**, I want per-user rate limiting (not just global), so one abusive user can't degrade the experience for everyone.
- **As a developer**, I want a simple `@cached(ttl=300)` decorator I can apply to any async endpoint, so caching is opt-in per route.

### Acceptance Criteria

#### Caching
- [ ] `GET /api/v1/projects` is cached in Redis for 5 minutes (TTL=300s)
- [ ] A second request to `GET /api/v1/projects` within 5 minutes returns the cached response (verifiable via `redis-cli MONITOR`)
- [ ] `PATCH /api/v1/projects/{id}` invalidates the projects cache for that org — the next GET hits the DB
- [ ] `GET /api/v1/labels` is cached similarly
- [ ] Cache keys follow the pattern `{namespace}:{org_id}:{params_hash}`
- [ ] The `@cached()` decorator is reusable and takes `ttl` and `namespace` arguments

#### Rate Limiting
- [ ] Each authenticated user is limited to 100 requests per 60-second sliding window
- [ ] Request #101 within the window returns `429 Too Many Requests` with a `Retry-After` header
- [ ] Unauthenticated requests are rate-limited by IP address
- [ ] Rate limiting is implemented as middleware (applies to all routes)
- [ ] Rate limit state is stored in Redis with automatic TTL expiry

### Behavior Table

| Scenario | Expected Result |
|----------|----------------|
| First `GET /projects` | Cache MISS → query DB → store in Redis → return |
| Second `GET /projects` (within TTL) | Cache HIT → return from Redis (no DB query) |
| `PATCH /projects/{id}` | Invalidate cache key → next GET is a fresh query |
| 100th request in 60s | `200 OK` (at the limit) |
| 101st request in 60s | `429 Too Many Requests` + `Retry-After: N` |
| After 60s window expires | Counter resets → requests succeed again |

---

## 🧠 Concepts
Cache-aside pattern · TTL · Cache invalidation strategies · Cache stampede prevention · Redis sliding window · `INCR` + `EXPIRE` for rate counting · `Retry-After` header · `@cached()` decorator pattern · Cache key design

## ✅ Checklist

- [ ] Setup Redis client wrapper in `cache/client.py` with typed `get()`, `set()`, `delete()`, `incr()`
- [ ] Implement `@cached(ttl=300, namespace="projects")` decorator
- [ ] Apply caching to `GET /projects` and `GET /labels`
- [ ] Implement cache invalidation on `PATCH /projects/{id}` and `DELETE /labels/{id}`
- [ ] Implement rate limiting middleware with Redis sliding window
- [ ] Return `429` with `Retry-After` header when limit exceeded
- [ ] Verify caching with `redis-cli MONITOR`
- [ ] Write tests for cache hit/miss and rate limit enforcement

## 📍 Stop Point 10.A — Caching Strategy Check

- [ ] Describe the cache-aside pattern step by step. What are alternatives?
- [ ] What is a cache stampede? How do you prevent it?
- [ ] You cache `GET /projects` for 5 min. Project renamed at minute 3. Who sees stale data? For how long?
- [ ] Why is cache invalidation "one of the two hard problems in CS"?

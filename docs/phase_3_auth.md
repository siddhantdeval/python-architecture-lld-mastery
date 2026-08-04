# Phase 3 — Authentication

## Objective
Implement a secure JWT-based authentication system with access tokens, refresh tokens, token blacklisting on logout, and a reusable `get_current_user` dependency that becomes the foundation for all protected routes.

---

## 📋 Requirements

### User Stories
- **As a new user**, I want to register with my email, password, and organization name, so an organization and admin user are created atomically for multi-tenancy.
- **As a returning user**, I want to log in and receive tokens containing my `org_id` and `role`, so I can make authenticated, tenant-isolated API calls.
- **As a logged-in user**, I want to silently refresh my access token using a refresh token, so I don't get logged out every 15 minutes.
- **As a security-conscious user**, I want to log out and have my refresh token immediately invalidated via Redis `jti` blacklisting, so no one can use my session after I leave.
- **As a frontend developer**, I want clear error codes distinguishing "token expired" from "invalid token" from "missing token", so I can show the right message or redirect to login.

### Acceptance Criteria
- [ ] `POST /auth/register` with `{ email, password, full_name, org_name }` atomically creates an `Organization`, a `User` (role=`admin`), and returns `201` with `{ access_token, refresh_token, token_type }`
- [ ] `POST /auth/register` with a duplicate email returns `409 Conflict`
- [ ] `POST /auth/login` with correct credentials returns `200` with tokens containing `sub`, `org_id`, `role`, and `jti` claims
- [ ] `POST /auth/login` with wrong password returns `401` with generic `"Invalid credentials"` — never reveals whether the email exists
- [ ] `POST /auth/refresh` with a valid refresh token returns a new access token
- [ ] `POST /auth/refresh` with an expired or blacklisted refresh token returns `401`
- [ ] `POST /auth/logout` stores the refresh token `jti` in Redis with a TTL equal to remaining token lifetime; subsequent refresh attempts fail
- [ ] `GET /users/me` with a valid access token returns the user profile
- [ ] `GET /users/me` without a token returns `401` with `"Not authenticated"`
- [ ] `GET /users/me` with an expired token returns `401` with `"Token has expired"`
- [ ] Access tokens expire after 15 minutes; refresh tokens after 7 days
- [ ] Passwords are hashed with bcrypt (never stored in plaintext)
- [ ] `SECRET_KEY` is never present in any source file — only in `.env`

### API Surface After This Phase

| Method | Endpoint | Auth | Request Body | Success Response |
|--------|----------|------|-------------|------------------|
| POST | `/auth/register` | None | `{email, password, full_name, org_name}` | `201` + tokens |
| POST | `/auth/login` | None | `{email, password}` | `200` + tokens |
| POST | `/auth/refresh` | None | `{refresh_token}` | `200` + new access token |
| POST | `/auth/logout` | Bearer | `{refresh_token}` | `200` + `{"message": "Logged out"}` |
| GET | `/users/me` | Bearer | — | `200` + user profile |

---

## 🧠 Concepts
bcrypt · JWT claims (sub, org_id, role, iat, exp, jti) · Access vs refresh tokens · Token blacklisting via Redis · FastAPI OAuth2PasswordBearer · `get_current_user` dependency · `dependency_overrides` for testing

## ✅ Checklist

- [ ] Add dependencies: `authlib`, `passlib[bcrypt]`
- [ ] Implement `core/security.py`:
  - `hash_password(plain) -> str`
  - `verify_password(plain, hashed) -> bool`
  - `create_access_token(user) -> str` (15 min, claims: sub, org_id, role, jti)
  - `create_refresh_token(user_id) -> str` (7 days, jti stored in Redis)
  - `decode_token(token) -> dict`
- [ ] Build all 4 auth routes in `api/v1/routes/auth.py`
- [ ] Create `get_current_user` dependency in `api/deps.py`
- [ ] Wire `dependency_overrides` pattern for tests
- [ ] Write integration tests for all auth endpoints (happy + error paths)

## 📍 Stop Point 3.A — Auth Security Check

- [ ] What is the difference between an access token and a refresh token? Why both?
- [ ] What is the `jti` claim and how does it enable logout?
- [ ] Someone steals your access token — what's the maximum damage window?
- [ ] What does `dependency_overrides` do? Why prefer it over `mock.patch`?

# Phase 6 — RBAC & Tenant Security

## Objective
Implement role-based access control and enforce strict multi-tenant isolation so that users can only access data within their organization, and actions are gated by their role (admin, member, viewer).

---

## 📋 Requirements

### User Stories
- **As an org admin**, I want to manage project members and invite users, so I can control who has access.
- **As a member**, I want to create and assign tasks within my projects, but not delete other people's tasks or manage members.
- **As a viewer**, I want to see tasks and projects I have access to, but not create or modify anything.
- **As a user in Org A**, I must never see any data from Org B — even if I construct API requests manually with Org B's resource IDs.
- **As a security engineer**, I want cross-tenant access to return `404` (not `403`), so attackers can't enumerate resource IDs across tenants.

### Acceptance Criteria
- [ ] A `viewer` calling `POST /api/v1/tasks` receives `403 Insufficient permissions`
- [ ] A `member` calling `DELETE /api/v1/tasks/{id}` on someone else's task receives `403`
- [ ] A `member` calling `DELETE /api/v1/tasks/{id}` on their own task succeeds
- [ ] An `admin` can delete any task in their org
- [ ] A valid Org B token requesting `GET /api/v1/tasks/{org_a_task_id}` receives `404` (not `403`)
- [ ] `GET /api/v1/organizations/{id}/members` is restricted to org admins
- [ ] Tampering with the `org_id` claim in a JWT does not grant access (signature verification prevents it)
- [ ] `require_role()` dependency works as a composable guard on any route
- [ ] Every permission boundary has at least one test covering the deny case

### Permission Matrix

| Action | viewer | member | admin |
|--------|--------|--------|-------|
| View tasks | ✅ | ✅ | ✅ |
| Create tasks | ❌ | ✅ | ✅ |
| Assign tasks | ❌ | ✅ | ✅ |
| Delete tasks | ❌ | own only | ✅ |
| Manage project members | ❌ | ❌ | ✅ |
| Invite org members | ❌ | ❌ | ✅ |

---

## 🧠 Concepts
Role enum · `require_role(*roles)` dependency factory · `require_project_member()` dependency · Tenant isolation via `org_id` scoping · 404 vs 403 for security · Guard composition

## ✅ Checklist

- [ ] Define `UserRole(str, Enum): ADMIN / MEMBER / VIEWER`
- [ ] Build `require_role(*roles)` dependency factory in `api/deps.py`
- [ ] Build `require_project_member(project_id)` dependency
- [ ] Apply guards to all routes per the permission matrix
- [ ] Ensure every repository query filters by `org_id` from JWT claims
- [ ] Write tests for every permission boundary (deny cases, not just happy paths)
- [ ] Write a cross-tenant isolation test proving Org A data is invisible to Org B

## 📍 Stop Point 6.A — Security Audit

- [ ] Prove with a test: Org B token cannot access Org A's tasks
- [ ] HTTP status for: wrong role (403), not project member (403), invalid token (401), expired token (401)?
- [ ] A user tampers with their JWT `org_id` — what prevents this?
- [ ] Why return `404` instead of `403` for cross-tenant access?

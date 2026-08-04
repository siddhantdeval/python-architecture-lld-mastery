# Phase 9 — WebSockets

## Objective
Implement real-time notifications using WebSockets so that connected users receive instant updates when tasks are assigned, completed, or commented on — without polling.

---

## 📋 Requirements

### User Stories
- **As a project member with the app open**, I want to see a notification instantly when a task is assigned to me, without refreshing the page.
- **As a project member**, I want to receive a real-time update when someone comments on a task I'm watching.
- **As a user with multiple tabs open**, I want notifications delivered to all my open tabs.
- **As a mobile/browser client developer**, I want WebSocket auth via query parameter (since the browser WebSocket API cannot send custom headers).
- **As a user who closes their browser tab**, I want my WebSocket connection cleaned up gracefully — no zombie connections.

### Acceptance Criteria
- [ ] `ws://localhost:8000/ws/notifications?token={jwt}` establishes a WebSocket connection
- [ ] Connecting with an invalid or expired token closes the connection with code `4001`
- [ ] When Task X is assigned to User A, User A receives a WS message: `{"event": "task_assigned", "task_id": "...", "title": "...", "assigned_by": "..."}`
- [ ] When a comment is added to Task X, all project members connected via WS receive a notification
- [ ] A user with 3 browser tabs open receives the notification on all 3 connections
- [ ] Closing a browser tab triggers `WebSocketDisconnect` which is handled gracefully (connection removed from manager)
- [ ] The `ConnectionManager` tracks connections per `user_id` (not per WebSocket instance alone)
- [ ] A user from Org B cannot receive notifications about Org A's tasks

### API Surface After This Phase

| Protocol | Endpoint | Auth | Description |
|----------|----------|------|-------------|
| WS | `/ws/notifications?token={jwt}` | Query param | Real-time notification stream |

### Event Types

| Event | Trigger | Recipients |
|-------|---------|------------|
| `task_assigned` | Task assigned to a user | The assignee |
| `task_completed` | Task status → done | All project members |
| `comment_added` | New comment on a task | All project members |
| `task_updated` | Task fields changed | The assignee |

---

## 🧠 Concepts
WebSocket protocol vs HTTP · Persistent bidirectional connections · `ConnectionManager` (singleton) · Auth via query param (browser WS API limitation) · `WebSocketDisconnect` handling · Broadcasting to user/project · Single-instance limitation · Redis Pub/Sub for multi-instance (advanced)

## ✅ Checklist

- [ ] Implement `ConnectionManager` class with `connect`, `disconnect`, `send_to_user`, `broadcast_to_project`
- [ ] Build `/ws/notifications?token={jwt}` endpoint — validate token before accepting
- [ ] Wire task assignment, completion, and comment events to push WS notifications
- [ ] Handle `WebSocketDisconnect` gracefully
- [ ] Write WebSocket tests with `httpx` async WS client

## 📍 Stop Point 9.A — WebSocket Check

- [ ] Fundamental difference between HTTP and WebSocket protocols?
- [ ] Why does WS auth use a query param instead of `Authorization` header?
- [ ] You scale to 3 app instances — does the `ConnectionManager` still work? Why not?
- [ ] How would you fix cross-instance broadcasting? (Hint: Redis Pub/Sub)

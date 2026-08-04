# Phase 8 — File Uploads

## Objective
Enable file attachments on tasks with upload validation, storage abstraction (local disk now, S3-swappable later), streaming downloads, and automated cleanup of orphaned files.

---

## 📋 Requirements

### User Stories
- **As a project member**, I want to attach files (screenshots, PDFs, documents) to a task, so relevant context lives alongside the work item.
- **As a project member**, I want to download an attachment as a streaming response, so large files don't cause timeouts or memory spikes.
- **As a developer**, I want the storage backend swappable between local disk and S3 via configuration — without changing any route or service code.
- **As an ops engineer**, I want orphaned files (files on disk with no DB record) cleaned up automatically, so storage doesn't leak.
- **As a security-conscious user**, I want file uploads validated by type and size, so malicious files or oversized payloads are rejected.

### Acceptance Criteria
- [ ] `POST /api/v1/tasks/{id}/attachments` accepts multipart file upload and returns `201` with the attachment metadata
- [ ] Uploading a file larger than 10MB returns `413 Request Entity Too Large`
- [ ] Uploading a file with a disallowed type (e.g., `.exe`) returns `400` with a descriptive error
- [ ] Allowed types: `image/png`, `image/jpeg`, `image/gif`, `application/pdf`, `.docx`, `.xlsx`
- [ ] `GET /api/v1/attachments/{id}` streams the file back with correct `Content-Type` header
- [ ] A user from Org B cannot download an attachment belonging to Org A (returns `404`)
- [ ] Swapping `STORAGE_BACKEND=local` to `STORAGE_BACKEND=s3` in `.env` changes the storage implementation with zero code changes in routes or services
- [ ] The `cleanup_orphaned_files` Celery task deletes files on disk that have no corresponding DB record
- [ ] Deleting a task (soft delete) does NOT delete its attachment files — they remain downloadable until hard-cleaned

### API Surface After This Phase

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/v1/tasks/{id}/attachments` | Bearer | Upload file attachment to a task |
| GET | `/api/v1/attachments/{id}` | Bearer | Stream download an attachment |
| DELETE | `/api/v1/attachments/{id}` | Bearer | Remove attachment record (admin/creator only) |

---

## 🧠 Concepts
`UploadFile` · Multipart form data · `StreamingResponse` · Python `Protocol` for storage abstraction · `LocalStorage` / `S3Storage` implementations · DI-based backend swap · File type/size validation · Orphaned file cleanup

## ✅ Checklist

- [ ] Define `StorageBackend` Protocol in `storage/base.py`
- [ ] Implement `LocalStorage` — saves to `uploads/{org_id}/{task_id}/`
- [ ] Stub `S3Storage` — same interface, `NotImplementedError` for now
- [ ] Inject storage via `Depends(get_storage)` — swap via `STORAGE_BACKEND` config
- [ ] Build upload endpoint with type whitelist and 10MB size limit
- [ ] Build download endpoint as `StreamingResponse`
- [ ] Add `cleanup_orphaned_files` Celery task
- [ ] Write tests for upload validation (size, type) and download streaming

## 📍 Stop Point 8.A — Storage Abstraction Check

- [ ] What is a Python `Protocol`? How does it differ from `ABC`?
- [ ] How do you swap LocalStorage → S3Storage with zero route code changes?
- [ ] What is a `StreamingResponse`? Why not just return `file.read()` bytes?
- [ ] What is an "orphaned file"? Give a concrete scenario where one is created.

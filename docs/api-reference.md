# API Reference

Complete reference for all TaskFlow API endpoints.

## Base URL

```
https://api.taskflow.io/v1
```

## Authentication

All endpoints require an API key in the Authorization header:

```
Authorization: Bearer YOUR_API_KEY
```

---

## Tasks

### List Tasks

Retrieve a paginated list of tasks.

```
GET /tasks
```

**Query Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `status` | string | Filter by status: `todo`, `in_progress`, `completed`, `archived` | - |
| `priority` | string | Filter by priority: `low`, `medium`, `high`, `urgent` | - |
| `project_id` | string | Filter by project | - |
| `tags` | string | Comma-separated list of tags | - |
| `due_before` | ISO 8601 | Tasks due before date | - |
| `due_after` | ISO 8601 | Tasks due after date | - |
| `search` | string | Full-text search in title/description | - |
| `limit` | integer | Number of results per page (max 100) | 20 |
| `offset` | integer | Pagination offset | 0 |
| `sort_by` | string | Sort field: `created_at`, `updated_at`, `due_date`, `priority` | `created_at` |
| `sort_order` | string | `asc` or `desc` | `desc` |

**Example Request:**

```bash
curl "https://api.taskflow.io/v1/tasks?status=in_progress&priority=high&limit=10" \
  -H "Authorization: Bearer $API_KEY"
```

**Example Response:**

```json
{
  "data": [
    {
      "id": "task_9876543210",
      "title": "Implement authentication",
      "description": "Add OAuth2 flow to the application",
      "status": "in_progress",
      "priority": "high",
      "due_date": "2026-03-15T17:00:00Z",
      "tags": ["backend", "security"],
      "project_id": "proj_1234567890",
      "assignee_id": "usr_1234567890",
      "created_at": "2026-02-27T10:00:00Z",
      "updated_at": "2026-02-27T14:30:00Z",
      "completed_at": null,
      "url": "https://api.taskflow.io/v1/tasks/task_9876543210"
    }
  ],
  "pagination": {
    "total": 45,
    "limit": 10,
    "offset": 0,
    "has_more": true
  }
}
```

---

### Create Task

Create a new task.

```
POST /tasks
```

**Request Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `title` | string | ✅ | Task title (max 200 chars) |
| `description` | string | ❌ | Detailed description (max 5000 chars) |
| `status` | string | ❌ | `todo`, `in_progress`, `completed`, `archived` (default: `todo`) |
| `priority` | string | ❌ | `low`, `medium`, `high`, `urgent` (default: `medium`) |
| `due_date` | ISO 8601 | ❌ | Due date and time |
| `tags` | array | ❌ | Array of tag strings (max 10 tags) |
| `project_id` | string | ❌ | Associate with a project |
| `assignee_id` | string | ❌ | Assign to a user |

**Example Request:**

```bash
curl -X POST https://api.taskflow.io/v1/tasks \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Review pull request #42",
    "description": "Check code quality and test coverage",
    "status": "todo",
    "priority": "medium",
    "due_date": "2026-03-01T12:00:00Z",
    "tags": ["code-review", "backend"],
    "project_id": "proj_1234567890"
  }'
```

**Example Response:**

```json
{
  "id": "task_abcdef123456",
  "title": "Review pull request #42",
  "description": "Check code quality and test coverage",
  "status": "todo",
  "priority": "medium",
  "due_date": "2026-03-01T12:00:00Z",
  "tags": ["code-review", "backend"],
  "project_id": "proj_1234567890",
  "assignee_id": null,
  "created_at": "2026-02-27T20:15:00Z",
  "updated_at": "2026-02-27T20:15:00Z",
  "completed_at": null,
  "url": "https://api.taskflow.io/v1/tasks/task_abcdef123456"
}
```

---

### Get Task

Retrieve a specific task by ID.

```
GET /tasks/{task_id}
```

**Example Request:**

```bash
curl https://api.taskflow.io/v1/tasks/task_9876543210 \
  -H "Authorization: Bearer $API_KEY"
```

**Example Response:** *(Same format as Create Task response)*

---

### Update Task

Update one or more fields of a task.

```
PATCH /tasks/{task_id}
```

**Request Body:** *(Include only fields to update)*

| Field | Type | Description |
|-------|------|-------------|
| `title` | string | New title |
| `description` | string | New description |
| `status` | string | New status |
| `priority` | string | New priority |
| `due_date` | ISO 8601 | New due date (null to remove) |
| `tags` | array | Replace all tags |
| `assignee_id` | string | Reassign task (null to unassign) |

**Example Request:**

```bash
curl -X PATCH https://api.taskflow.io/v1/tasks/task_9876543210 \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "completed",
    "completed_at": "2026-02-27T21:00:00Z"
  }'
```

---

### Delete Task

Permanently delete a task.

```
DELETE /tasks/{task_id}
```

**Example Request:**

```bash
curl -X DELETE https://api.taskflow.io/v1/tasks/task_9876543210 \
  -H "Authorization: Bearer $API_KEY"
```

**Response:** `204 No Content`

---

## Projects

### List Projects

```
GET /projects
```

**Query Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `status` | string | `active`, `archived`, `completed` | `active` |
| `limit` | integer | Results per page (max 50) | 20 |
| `offset` | integer | Pagination offset | 0 |

**Example Response:**

```json
{
  "data": [
    {
      "id": "proj_1234567890",
      "name": "Website Redesign",
      "description": "Complete overhaul of company website",
      "status": "active",
      "color": "#3498db",
      "task_count": 24,
      "completed_task_count": 8,
      "created_at": "2026-01-15T10:00:00Z",
      "updated_at": "2026-02-27T14:00:00Z",
      "url": "https://api.taskflow.io/v1/projects/proj_1234567890"
    }
  ],
  "pagination": {
    "total": 5,
    "limit": 20,
    "offset": 0,
    "has_more": false
  }
}
```

---

### Create Project

```
POST /projects
```

**Request Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | ✅ | Project name (max 100 chars) |
| `description` | string | ❌ | Project description |
| `color` | string | ❌ | Hex color code (default: random) |
| `status` | string | ❌ | `active`, `archived` (default: `active`) |

**Example Request:**

```bash
curl -X POST https://api.taskflow.io/v1/projects \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Mobile App Launch",
    "description": "Q2 2026 mobile app release",
    "color": "#e74c3c"
  }'
```

---

### Get Project

```
GET /projects/{project_id}
```

**Additional fields in response:**
- `tasks` array (first 10 tasks)
- `members` array of project members

---

### Update Project

```
PATCH /projects/{project_id}
```

---

### Delete Project

```
DELETE /projects/{project_id}
```

⚠️ **Warning:** Deletes all associated tasks!

---

## User

### Get Current User

```
GET /user
```

**Example Response:**

```json
{
  "id": "usr_1234567890",
  "name": "Your Name",
  "email": "your-email@example.com",
  "avatar_url": "https://cdn.taskflow.io/avatars/usr_1234567890.png",
  "plan": "pro",
  "tasks_created": 156,
  "tasks_completed": 142,
  "projects_created": 8,
  "created_at": "2026-01-01T00:00:00Z",
  "timezone": "America/New_York"
}
```

---

## Batch Operations

### Batch Update Tasks

Update multiple tasks at once.

```
POST /tasks/batch
```

**Request Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task_ids` | array | ✅ | Array of task IDs to update |
| `updates` | object | ✅ | Fields to update (same as PATCH /tasks) |

**Example:** Mark 5 tasks as completed:

```bash
curl -X POST https://api.taskflow.io/v1/tasks/batch \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "task_ids": ["task_1", "task_2", "task_3", "task_4", "task_5"],
    "updates": {
      "status": "completed",
      "completed_at": "2026-02-27T22:00:00Z"
    }
  }'
```

---

## System

### Health Check

```
GET /health
```

**Response:**

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2026-02-27T20:20:00Z"
}
```

### API Status

```
GET /status
```

Returns detailed system status and metrics.

---

## Data Types

### Task Object

```json
{
  "id": "string",              // Unique identifier
  "title": "string",           // Task title
  "description": "string",     // Task description (optional)
  "status": "string",          // todo, in_progress, completed, archived
  "priority": "string",        // low, medium, high, urgent
  "due_date": "ISO 8601",      // Due timestamp (optional)
  "tags": ["string"],          // Array of tags
  "project_id": "string",      // Parent project (optional)
  "assignee_id": "string",     // Assigned user (optional)
  "created_at": "ISO 8601",    // Creation timestamp
  "updated_at": "ISO 8601",    // Last update timestamp
  "completed_at": "ISO 8601",  // Completion timestamp (optional)
  "url": "string"              // API URL for this task
}
```

### Priority Levels

| Level | Description |
|-------|-------------|
| `low` | Can be done anytime |
| `medium` | Should be done soon (default) |
| `high` | Important, needs attention |
| `urgent` | Critical, do immediately |

### Status Values

| Status | Description |
|--------|-------------|
| `todo` | Not started yet |
| `in_progress` | Currently being worked on |
| `completed` | Done |
| `archived` | Hidden from active view |

---

## See Also

- [Getting Started](getting-started.md) - Your first API calls
- [Error Handling](errors.md) - Handling errors gracefully
- [Rate Limits](rate-limits.md) - Staying within limits
- [Examples](../examples/) - Code in your language
# Getting Started with TaskFlow API

Welcome! This guide will get you from zero to your first API call in 5 minutes.

## 📋 Prerequisites

- A TaskFlow account (free to create)
- API client (curl, Postman, or your favorite HTTP library)
- Basic knowledge of REST APIs and JSON

## 🏃‍♂️ Step 1: Get Your API Key

All API requests require authentication via API key in the header.

### Create an Account

```bash
curl -X POST https://api.taskflow.io/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "your-email@example.com",
    "name": "Your Name",
    "organization": "Your Company"
  }'
```

**Response:**
```json
{
  "user_id": "usr_1234567890",
  "api_key": "tf_live_abcdefghijklmnopqrstuvwxyz123456",
  "email": "your-email@example.com",
  "created_at": "2026-02-27T20:00:00Z"
}
```

⚠️ **Save your API key immediately** — it won't be shown again!

### Store Your API Key Securely

```bash
# Option 1: Environment variable
export TASKFLOW_API_KEY="tf_live_abcdefghijklmnopqrstuvwxyz123456"

# Option 2: .env file (add to .gitignore!)
echo "TASKFLOW_API_KEY=tf_live_abcdefghijklmnopqrstuvwxyz123456" > .env
```

## 🌐 Step 2: Understand Base URLs

```
Production:  https://api.taskflow.io/v1
Sandbox:     https://sandbox-api.taskflow.io/v1
```

**Pro tip:** Use the sandbox for development to avoid affecting production data.

## 📝 Step 3: Make Your First Request

### Test Authentication

```bash
curl https://api.taskflow.io/v1/user \
  -H "Authorization: Bearer $TASKFLOW_API_KEY"
```

**Expected Response:**
```json
{
  "id": "usr_1234567890",
  "name": "Your Name",
  "email": "your-email@example.com",
  "plan": "free",
  "tasks_created": 0,
  "projects_created": 0
}
```

✅ **Success!** Your API key is working.

## 🎯 Step 4: Create Your First Task

```bash
curl -X POST https://api.taskflow.io/v1/tasks \
  -H "Authorization: Bearer $TASKFLOW_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Learn TaskFlow API",
    "description": "Complete the getting started guide",
    "status": "in_progress",
    "priority": "high",
    "due_date": "2026-03-01T17:00:00Z",
    "tags": ["learning", "api"]
  }'
```

**Response:**
```json
{
  "id": "task_9876543210",
  "title": "Learn TaskFlow API",
  "description": "Complete the getting started guide",
  "status": "in_progress",
  "priority": "high",
  "due_date": "2026-03-01T17:00:00Z",
  "tags": ["learning", "api"],
  "created_at": "2026-02-27T20:05:00Z",
  "updated_at": "2026-02-27T20:05:00Z",
  "url": "https://api.taskflow.io/v1/tasks/task_9876543210"
}
```

## 📖 Step 5: Retrieve Your Tasks

### List All Tasks

```bash
curl https://api.taskflow.io/v1/tasks \
  -H "Authorization: Bearer $TASKFLOW_API_KEY"
```

### Filter by Status

```bash
curl "https://api.taskflow.io/v1/tasks?status=in_progress" \
  -H "Authorization: Bearer $TASKFLOW_API_KEY"
```

### Get Specific Task

```bash
curl https://api.taskflow.io/v1/tasks/task_9876543210 \
  -H "Authorization: Bearer $TASKFLOW_API_KEY"
```

## 🔧 Common Headers

Every request should include:

| Header | Value | Required |
|--------|-------|----------|
| `Authorization` | `Bearer YOUR_API_KEY` | ✅ Yes |
| `Content-Type` | `application/json` | ✅ For POST/PUT/PATCH |
| `Accept` | `application/json` | ❌ Optional |

## 🆘 Need Help?

- **API not responding?** Check status at `GET /health`
- **Getting 401 errors?** Verify your API key is correct
- **Rate limited?** See [Rate Limits](rate-limits.md)
- **Unexpected errors?** Check [Error Handling](errors.md)

## 🎓 Next Steps

Now that you've made your first requests:

1. 📚 Read the full [API Reference](api-reference.md)
2. 💻 Check out [code examples](../examples/) in your language
3. 🔔 Set up [webhooks](webhooks.md) for real-time updates
4. 📊 Learn about [pagination](pagination.md) for large datasets

## 📞 Quick Reference Card

```bash
# Create task
curl -X POST https://api.taskflow.io/v1/tasks \
  -H "Authorization: Bearer $API_KEY" \
  -d '{"title":"My Task","priority":"medium"}'

# List tasks
curl https://api.taskflow.io/v1/tasks \
  -H "Authorization: Bearer $API_KEY"

# Update task
curl -X PATCH https://api.taskflow.io/v1/tasks/TASK_ID \
  -H "Authorization: Bearer $API_KEY" \
  -d '{"status":"completed"}'

# Delete task
curl -X DELETE https://api.taskflow.io/v1/tasks/TASK_ID \
  -H "Authorization: Bearer $API_KEY"
```

---

*Ready for more? Head to the [API Reference](api-reference.md) →*
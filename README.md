# TaskFlow API

*Modern task management API for developers*

[![API Version](https://img.shields.io/badge/API-v1.0-blue)](https://api.taskflow.io/v1)
[![Documentation](https://img.shields.io/badge/docs-passing-green)](https://docs.taskflow.io)
[![License](https://img.shields.io/badge/license-MIT-yellow)](LICENSE)

TaskFlow is a powerful REST API for task and project management. Built for developers who need reliable, scalable task management in their applications.

## 🚀 Quick Start

```bash
# Get your API key
curl -X POST https://api.taskflow.io/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "dev@example.com", "name": "Developer"}'

# Create your first task
curl -X POST https://api.taskflow.io/v1/tasks \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Build portfolio project",
    "description": "Create API documentation demo",
    "priority": "high",
    "due_date": "2026-03-01T00:00:00Z"
  }'
```

## 📚 Documentation

- [Getting Started](docs/getting-started.md) - Authentication, base URLs, first request
- [API Reference](docs/api-reference.md) - Complete endpoint documentation
- [Error Handling](docs/errors.md) - Status codes and error responses
- [Rate Limits](docs/rate-limits.md) - Usage limits and best practices
- [SDKs & Examples](examples/) - Code samples in Python, JavaScript, Ruby

## 🎯 Features

- **CRUD Operations** - Create, read, update, delete tasks and projects
- **Advanced Filtering** - Filter by status, priority, due date, tags
- **Batch Operations** - Update multiple tasks at once
- **Webhooks** - Real-time notifications on task changes
- **Pagination** - Handle large datasets efficiently
- **Search** - Full-text search across tasks and projects

## 💡 Use Cases

- **Project Management Tools** - Build your own Trello/Asana alternative
- **Team Collaboration** - Integrate task management into Slack/Discord bots
- **Client Portals** - Give clients visibility into project progress
- **Automation Workflows** - Trigger actions based on task status changes

## 🔗 Base URLs

```
Production:  https://api.taskflow.io/v1
Sandbox:     https://sandbox-api.taskflow.io/v1
```

## 📖 API Status

Check API health: `GET https://api.taskflow.io/v1/health`

## 🤝 Support

- 📧 Email: support@taskflow.io
- 💬 Discord: [Join our community](https://discord.gg/taskflow)
- 🐛 Issues: [GitHub Issues](https://github.com/taskflow/api/issues)

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

---

*Built with ❤️ for developers who ship*
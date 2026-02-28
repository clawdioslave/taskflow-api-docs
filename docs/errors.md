# Error Handling

TaskFlow API uses conventional HTTP response codes and returns detailed error information to help you debug issues.

## HTTP Status Codes

| Code | Meaning | Description |
|------|---------|-------------|
| `200` | OK | Request succeeded |
| `201` | Created | Resource created successfully |
| `204` | No Content | Request succeeded, no body returned |
| `400` | Bad Request | Invalid request format or parameters |
| `401` | Unauthorized | Missing or invalid API key |
| `403` | Forbidden | Valid API key but insufficient permissions |
| `404` | Not Found | Resource doesn't exist |
| `409` | Conflict | Resource conflict (e.g., duplicate) |
| `422` | Unprocessable Entity | Validation error |
| `429` | Too Many Requests | Rate limit exceeded |
| `500` | Internal Server Error | Something went wrong on our end |
| `503` | Service Unavailable | Temporary outage or maintenance |

---

## Error Response Format

All errors return a consistent JSON structure:

```json
{
  "error": {
    "code": "error_code",
    "message": "Human-readable description",
    "details": {},
    "request_id": "req_1234567890"
  }
}
```

### Error Fields

| Field | Type | Description |
|-------|------|-------------|
| `code` | string | Machine-readable error code |
| `message` | string | Human-readable explanation |
| `details` | object | Additional context (varies by error) |
| `request_id` | string | Unique ID for this request (include in support tickets) |

---

## Common Errors

### Authentication Errors

#### Invalid API Key (401)

```json
{
  "error": {
    "code": "invalid_api_key",
    "message": "The provided API key is invalid or has been revoked",
    "details": {},
    "request_id": "req_abc123def456"
  }
}
```

**How to fix:**
- Check your API key is correct
- Ensure you're using `Bearer YOUR_API_KEY` format
- Verify the key hasn't been revoked in your dashboard

#### Missing API Key (401)

```json
{
  "error": {
    "code": "missing_api_key",
    "message": "No API key provided. Include it in the Authorization header as: Bearer YOUR_API_KEY",
    "details": {},
    "request_id": "req_def456ghi789"
  }
}
```

**How to fix:**
- Add `Authorization: Bearer YOUR_API_KEY` header

---

### Validation Errors (422)

#### Missing Required Field

```json
{
  "error": {
    "code": "validation_error",
    "message": "Request validation failed",
    "details": {
      "field": "title",
      "issue": "required",
      "message": "Title is required"
    },
    "request_id": "req_ghi789jkl012"
  }
}
```

**How to fix:**
- Include the required field in your request body
- Check the API reference for required fields

#### Invalid Field Value

```json
{
  "error": {
    "code": "validation_error",
    "message": "Request validation failed",
    "details": {
      "field": "priority",
      "issue": "invalid_value",
      "message": "Priority must be one of: low, medium, high, urgent",
      "received": "critical"
    },
    "request_id": "req_jkl012mno345"
  }
}
```

**How to fix:**
- Use only valid enum values
- Check field type requirements

#### String Too Long

```json
{
  "error": {
    "code": "validation_error",
    "message": "Request validation failed",
    "details": {
      "field": "title",
      "issue": "too_long",
      "message": "Title must not exceed 200 characters",
      "max_length": 200,
      "current_length": 245
    },
    "request_id": "req_mno345pqr678"
  }
}
```

---

### Resource Errors

#### Not Found (404)

```json
{
  "error": {
    "code": "resource_not_found",
    "message": "The requested task does not exist",
    "details": {
      "resource": "task",
      "id": "task_nonexistent123"
    },
    "request_id": "req_pqr678stu901"
  }
}
```

**How to fix:**
- Verify the resource ID is correct
- Check if the resource was deleted
- List resources to find valid IDs

#### Already Exists (409)

```json
{
  "error": {
    "code": "resource_conflict",
    "message": "A project with this name already exists",
    "details": {
      "field": "name",
      "value": "My Project"
    },
    "request_id": "req_stu901vwx234"
  }
}
```

---

### Rate Limit Errors (429)

```json
{
  "error": {
    "code": "rate_limit_exceeded",
    "message": "API rate limit exceeded. Please slow down your requests.",
    "details": {
      "limit": 100,
      "window": "60 seconds",
      "retry_after": 45
    },
    "request_id": "req_vwx234yza567"
  }
}
```

**How to fix:**
- Wait `retry_after` seconds before retrying
- Implement exponential backoff
- Consider upgrading your plan for higher limits
- See [Rate Limits](rate-limits.md) for details

---

### Server Errors (500, 503)

```json
{
  "error": {
    "code": "internal_error",
    "message": "An unexpected error occurred. Our team has been notified.",
    "details": {},
    "request_id": "req_yza567bcd890"
  }
}
```

**How to fix:**
- Retry the request after a few seconds
- Check [status page](https://status.taskflow.io)
- Contact support with the `request_id` if persistent

---

## Error Handling Best Practices

### 1. Check Status Codes First

```python
import requests

response = requests.get('https://api.taskflow.io/v1/tasks/task_123')

if response.status_code == 200:
    data = response.json()
    # Process data
elif response.status_code == 404:
    print("Task not found")
elif response.status_code == 429:
    # Handle rate limit
    retry_after = response.json()['error']['details']['retry_after']
    time.sleep(retry_after)
else:
    # Handle other errors
    error = response.json()['error']
    print(f"Error {error['code']}: {error['message']}")
```

### 2. Implement Retry Logic

```python
import time
import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry

def requests_retry_session(
    retries=3,
    backoff_factor=0.3,
    status_forcelist=(500, 502, 503, 504)
):
    session = requests.Session()
    retry = Retry(
        total=retries,
        read=retries,
        connect=retries,
        backoff_factor=backoff_factor,
        status_forcelist=status_forcelist,
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session

# Use it
session = requests_retry_session()
response = session.get('https://api.taskflow.io/v1/tasks')
```

### 3. Log Request IDs

Always log the `request_id` for debugging:

```python
import logging

logging.basicConfig(level=logging.ERROR)

def api_call_with_logging():
    response = requests.get('https://api.taskflow.io/v1/tasks')
    
    if not response.ok:
        error_data = response.json().get('error', {})
        request_id = error_data.get('request_id', 'unknown')
        logging.error(f"API Error - Request ID: {request_id}, Status: {response.status_code}")
        
        if response.status_code >= 500:
            # Report to your error tracking
            sentry.capture_exception(error_data)
```

### 4. Handle Validation Errors Gracefully

```python
def create_task(data):
    response = requests.post(
        'https://api.taskflow.io/v1/tasks',
        headers={'Authorization': f'Bearer {API_KEY}'},
        json=data
    )
    
    if response.status_code == 422:
        error = response.json()['error']
        details = error.get('details', {})
        
        field = details.get('field')
        issue = details.get('issue')
        message = details.get('message')
        
        # Show user-friendly error
        if issue == 'required':
            return {'success': False, 'error': f'{field} is required'}
        elif issue == 'too_long':
            max_len = details.get('max_length')
            return {'success': False, 'error': f'{field} must be under {max_len} characters'}
        else:
            return {'success': False, 'error': message}
    
    return {'success': True, 'data': response.json()}
```

---

## Error Code Reference

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `invalid_api_key` | 401 | API key is invalid or revoked |
| `missing_api_key` | 401 | No API key provided |
| `insufficient_permissions` | 403 | Valid key but not authorized for this action |
| `resource_not_found` | 404 | Requested resource doesn't exist |
| `resource_conflict` | 409 | Resource already exists or conflict |
| `validation_error` | 422 | Request failed validation |
| `rate_limit_exceeded` | 429 | Too many requests |
| `internal_error` | 500 | Server error |
| `service_unavailable` | 503 | Service temporarily unavailable |

---

## Getting Help

If you encounter persistent errors:

1. **Check the docs** - Make sure you're using the API correctly
2. **Verify your request** - Use tools like Postman or curl to test
3. **Include request_id** - When contacting support, always include this
4. **Check status page** - Verify it's not a known outage

**Support:** support@taskflow.io | Include your `request_id`
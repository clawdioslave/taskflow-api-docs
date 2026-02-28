# Rate Limits

To ensure fair usage and platform stability, TaskFlow API implements rate limiting. This guide explains the limits and how to work within them.

## Rate Limit Tiers

| Plan | Requests/Min | Burst Limit | Monthly Requests |
|------|--------------|-------------|------------------|
| **Free** | 100 | 150 | 10,000 |
| **Pro** | 500 | 750 | 100,000 |
| **Enterprise** | 2,000 | 3,000 | Unlimited |

**Note:** Rate limits are per API key, not per account.

---

## Understanding Rate Limits

### What Counts as a Request?

Every HTTP call to the API counts as one request:

- ✅ `GET /tasks` - 1 request
- ✅ `POST /tasks` - 1 request  
- ✅ `PATCH /tasks/{id}` - 1 request
- ✅ `DELETE /tasks/{id}` - 1 request

**Batch operations count as 1 request regardless of items processed:**

- ✅ `POST /tasks/batch` with 50 task IDs = 1 request

### Rate Limit Headers

Every response includes rate limit information:

```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 87
X-RateLimit-Reset: 1645981200
```

| Header | Description |
|--------|-------------|
| `X-RateLimit-Limit` | Maximum requests allowed per minute |
| `X-RateLimit-Remaining` | Requests remaining in current window |
| `X-RateLimit-Reset` | Unix timestamp when limit resets |

---

## Handling Rate Limits

### When You Hit the Limit (429 Error)

If you exceed the rate limit, you'll receive a `429 Too Many Requests` response:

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
    "request_id": "req_abc123def456"
  }
}
```

**The `retry_after` field tells you exactly how many seconds to wait.**

### Best Practice: Exponential Backoff

```python
import time
import requests

def api_request_with_backoff(url, max_retries=3):
    for attempt in range(max_retries):
        response = requests.get(url, headers={'Authorization': f'Bearer {API_KEY}'})
        
        if response.status_code == 429:
            # Get retry delay
            retry_after = response.json()['error']['details'].get('retry_after', 60)
            
            # Exponential backoff: wait longer each retry
            wait_time = retry_after * (2 ** attempt)
            print(f"Rate limited. Waiting {wait_time} seconds...")
            time.sleep(wait_time)
            continue
            
        elif response.status_code == 200:
            return response.json()
        else:
            response.raise_for_status()
    
    raise Exception("Max retries exceeded")
```

---

## Optimization Strategies

### 1. Use Pagination

Don't fetch all data at once. Use `limit` and `offset`:

```python
# ❌ Bad: Fetching everything
tasks = requests.get('/tasks').json()  # 1000 tasks = slow

# ✅ Good: Paginated fetching
def get_all_tasks_paginated():
    all_tasks = []
    offset = 0
    limit = 100
    
    while True:
        response = requests.get(f'/tasks?limit={limit}&offset={offset}')
        data = response.json()
        
        all_tasks.extend(data['data'])
        
        if not data['pagination']['has_more']:
            break
            
        offset += limit
    
    return all_tasks
```

### 2. Batch Operations

Update multiple tasks in one request:

```python
# ❌ Bad: 50 separate requests
for task_id in task_ids:
    requests.patch(f'/tasks/{task_id}', json={'status': 'completed'})
    # 50 requests!

# ✅ Good: 1 batch request
requests.post('/tasks/batch', json={
    'task_ids': task_ids,
    'updates': {'status': 'completed'}
})
# 1 request!
```

### 3. Cache Responses

Cache data that doesn't change frequently:

```python
import time
from functools import lru_cache

# Cache user data for 5 minutes
_user_cache = {}
_user_cache_time = {}

def get_user_cached():
    cache_key = 'current_user'
    now = time.time()
    
    # Return cached if fresh (< 5 minutes old)
    if cache_key in _user_cache:
        if now - _user_cache_time[cache_key] < 300:  # 5 minutes
            return _user_cache[cache_key]
    
    # Fetch fresh data
    response = requests.get('/user', headers={'Authorization': f'Bearer {API_KEY}'})
    user = response.json()
    
    # Update cache
    _user_cache[cache_key] = user
    _user_cache_time[cache_key] = now
    
    return user
```

### 4. Use Webhooks Instead of Polling

Instead of constantly checking for updates, use webhooks:

```python
# ❌ Bad: Polling every minute (wastes requests)
while True:
    tasks = requests.get('/tasks').json()
    # Process tasks
    time.sleep(60)  # 1440 requests per day!

# ✅ Good: Webhooks (0 polling requests)
# Set up webhook endpoint to receive updates
# Only uses requests when data actually changes
```

---

## Monitoring Your Usage

### Check Current Usage

```bash
curl https://api.taskflow.io/v1/usage \
  -H "Authorization: Bearer $API_KEY"
```

**Response:**

```json
{
  "plan": "pro",
  "requests_this_minute": 23,
  "requests_today": 1847,
  "requests_this_month": 45231,
  "monthly_limit": 100000,
  "reset_date": "2026-03-01T00:00:00Z"
}
```

### Set Up Usage Alerts

Get notified when approaching limits:

```python
import requests

def check_usage_and_alert():
    response = requests.get(
        'https://api.taskflow.io/v1/usage',
        headers={'Authorization': f'Bearer {API_KEY}'}
    )
    usage = response.json()
    
    monthly_percent = (usage['requests_this_month'] / usage['monthly_limit']) * 100
    
    if monthly_percent >= 80:
        send_alert(f"Warning: {monthly_percent:.1f}% of monthly API limit used")
    
    if monthly_percent >= 95:
        send_alert(f"CRITICAL: {monthly_percent:.1f}% of monthly API limit used! Upgrade plan or reduce usage.")
```

---

## Plan Upgrades

### When to Upgrade

| Scenario | Recommendation |
|----------|----------------|
| Hitting 100 req/min regularly | Upgrade to Pro |
| Batch operations taking too long | Upgrade to Pro for higher burst |
| Approaching monthly limit | Upgrade or optimize usage |
| Need dedicated support | Upgrade to Enterprise |

### Upgrade Process

1. Visit [dashboard](https://dashboard.taskflow.io/billing)
2. Select new plan
3. Prorated billing automatically applied
4. New limits effective immediately

---

## FAQ

**Q: Do webhook calls count against my rate limit?**

A: No, incoming webhooks don't count. Only outbound API requests count.

**Q: What happens if I exceed my monthly limit?**

A: Requests will return 429 errors until your billing cycle resets or you upgrade.

**Q: Can I purchase additional requests without upgrading?**

A: Yes, contact support to add request packs to your account.

**Q: Do cached responses count against the limit?**

A: No, client-side caching doesn't use API requests.

**Q: Is the rate limit per IP or per API key?**

A: Per API key. Multiple apps using the same key share the limit.

---

## Tips for Efficient API Usage

1. **Batch when possible** - Use `/tasks/batch` for bulk updates
2. **Filter on the server** - Use query params instead of filtering client-side
3. **Request only what you need** - Don't fetch all fields if you only need a few
4. **Implement caching** - Cache user data, projects, and infrequently changed data
5. **Use webhooks** - Avoid polling for real-time updates
6. **Monitor headers** - Check `X-RateLimit-Remaining` before making requests
7. **Handle 429s gracefully** - Implement retry logic with exponential backoff

---

## Need Higher Limits?

Contact sales for Enterprise pricing:
- Custom rate limits
- Dedicated infrastructure
- SLA guarantees
- Priority support

**Email:** sales@taskflow.io
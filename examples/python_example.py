"""
TaskFlow API - Python Examples
Complete examples for common operations
"""

import requests
import os
from typing import Optional, List, Dict, Any

# Configuration
API_KEY = os.environ.get('TASKFLOW_API_KEY', 'your-api-key-here')
BASE_URL = 'https://api.taskflow.io/v1'

class TaskFlowClient:
    """Python client for TaskFlow API"""
    
    def __init__(self, api_key: str, base_url: str = BASE_URL):
        self.api_key = api_key
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        })
    
    # ========== TASKS ==========
    
    def list_tasks(
        self,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        project_id: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> Dict[str, Any]:
        """List tasks with optional filters"""
        params = {
            'limit': limit,
            'offset': offset
        }
        if status:
            params['status'] = status
        if priority:
            params['priority'] = priority
        if project_id:
            params['project_id'] = project_id
        
        response = self.session.get(f'{self.base_url}/tasks', params=params)
        response.raise_for_status()
        return response.json()
    
    def create_task(
        self,
        title: str,
        description: Optional[str] = None,
        priority: str = 'medium',
        status: str = 'todo',
        due_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
        project_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a new task"""
        data = {
            'title': title,
            'priority': priority,
            'status': status
        }
        if description:
            data['description'] = description
        if due_date:
            data['due_date'] = due_date
        if tags:
            data['tags'] = tags
        if project_id:
            data['project_id'] = project_id
        
        response = self.session.post(f'{self.base_url}/tasks', json=data)
        response.raise_for_status()
        return response.json()
    
    def get_task(self, task_id: str) -> Dict[str, Any]:
        """Get a specific task by ID"""
        response = self.session.get(f'{self.base_url}/tasks/{task_id}')
        response.raise_for_status()
        return response.json()
    
    def update_task(
        self,
        task_id: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Update task fields"""
        response = self.session.patch(
            f'{self.base_url}/tasks/{task_id}',
            json=kwargs
        )
        response.raise_for_status()
        return response.json()
    
    def complete_task(self, task_id: str) -> Dict[str, Any]:
        """Mark task as completed"""
        from datetime import datetime
        return self.update_task(
            task_id,
            status='completed',
            completed_at=datetime.utcnow().isoformat() + 'Z'
        )
    
    def delete_task(self, task_id: str) -> bool:
        """Delete a task"""
        response = self.session.delete(f'{self.base_url}/tasks/{task_id}')
        return response.status_code == 204
    
    def batch_update_tasks(
        self,
        task_ids: List[str],
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update multiple tasks at once"""
        data = {
            'task_ids': task_ids,
            'updates': updates
        }
        response = self.session.post(
            f'{self.base_url}/tasks/batch',
            json=data
        )
        response.raise_for_status()
        return response.json()
    
    # ========== PROJECTS ==========
    
    def list_projects(self, status: str = 'active') -> Dict[str, Any]:
        """List all projects"""
        response = self.session.get(
            f'{self.base_url}/projects',
            params={'status': status}
        )
        response.raise_for_status()
        return response.json()
    
    def create_project(
        self,
        name: str,
        description: Optional[str] = None,
        color: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a new project"""
        data = {'name': name}
        if description:
            data['description'] = description
        if color:
            data['color'] = color
        
        response = self.session.post(
            f'{self.base_url}/projects',
            json=data
        )
        response.raise_for_status()
        return response.json()
    
    # ========== USER ==========
    
    def get_user(self) -> Dict[str, Any]:
        """Get current user info"""
        response = self.session.get(f'{self.base_url}/user')
        response.raise_for_status()
        return response.json()


# ========== EXAMPLE USAGE ==========

def example_basic_usage():
    """Basic API usage examples"""
    client = TaskFlowClient(API_KEY)
    
    # Get user info
    user = client.get_user()
    print(f"Logged in as: {user['name']}")
    
    # Create a task
    task = client.create_task(
        title="Review API documentation",
        description="Check for completeness and accuracy",
        priority="high",
        tags=["documentation", "review"]
    )
    print(f"Created task: {task['id']}")
    
    # List all tasks
    tasks = client.list_tasks(limit=10)
    print(f"Found {tasks['pagination']['total']} total tasks")
    
    # Complete the task
    completed = client.complete_task(task['id'])
    print(f"Task status: {completed['status']}")

def example_project_workflow():
    """Complete project workflow example"""
    client = TaskFlowClient(API_KEY)
    
    # Create a project
    project = client.create_project(
        name="Website Redesign",
        description="Q2 website overhaul project",
        color="#3498db"
    )
    project_id = project['id']
    print(f"Created project: {project['name']}")
    
    # Create multiple tasks in the project
    tasks = [
        ("Design mockups", "high"),
        ("Write copy", "medium"),
        ("Implement frontend", "high"),
        ("Testing", "medium"),
    ]
    
    task_ids = []
    for title, priority in tasks:
        task = client.create_task(
            title=title,
            priority=priority,
            project_id=project_id,
            tags=["website", "redesign"]
        )
        task_ids.append(task['id'])
        print(f"  Added task: {title}")
    
    # Complete all tasks in batch
    client.batch_update_tasks(
        task_ids,
        {'status': 'completed'}
    )
    print(f"Marked {len(task_ids)} tasks as completed")

def example_error_handling():
    """Error handling example"""
    client = TaskFlowClient(API_KEY)
    
    try:
        # Try to get a non-existent task
        task = client.get_task("task_nonexistent123")
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            error_data = e.response.json()
            print(f"Task not found: {error_data['error']['message']}")
        elif e.response.status_code == 429:
            error_data = e.response.json()
            retry_after = error_data['error']['details']['retry_after']
            print(f"Rate limited. Retry after {retry_after} seconds")
        else:
            print(f"API Error: {e}")

def example_pagination():
    """Fetch all tasks with pagination"""
    client = TaskFlowClient(API_KEY)
    
    all_tasks = []
    offset = 0
    limit = 100
    
    while True:
        response = client.list_tasks(limit=limit, offset=offset)
        all_tasks.extend(response['data'])
        
        print(f"Fetched {len(response['data'])} tasks (offset: {offset})")
        
        if not response['pagination']['has_more']:
            break
        
        offset += limit
    
    print(f"Total tasks fetched: {len(all_tasks)}")
    return all_tasks

if __name__ == '__main__':
    print("TaskFlow API Python Examples")
    print("=" * 40)
    
    # Uncomment to run examples:
    # example_basic_usage()
    # example_project_workflow()
    # example_error_handling()
    # example_pagination()
    
    print("\nExamples loaded. Uncomment function calls to run.")
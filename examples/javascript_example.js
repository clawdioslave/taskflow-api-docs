// TaskFlow API - JavaScript/Node.js Examples
// Complete examples for common operations

const axios = require('axios');

const API_KEY = process.env.TASKFLOW_API_KEY || 'your-api-key-here';
const BASE_URL = 'https://api.taskflow.io/v1';

// Create configured axios instance
const client = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Authorization': `Bearer ${API_KEY}`,
    'Content-Type': 'application/json'
  }
});

// ========== TASKS ==========

/**
 * List tasks with optional filters
 */
async function listTasks(options = {}) {
  const params = {
    limit: options.limit || 20,
    offset: options.offset || 0,
    ...(options.status && { status: options.status }),
    ...(options.priority && { priority: options.priority }),
    ...(options.projectId && { project_id: options.projectId })
  };
  
  const response = await client.get('/tasks', { params });
  return response.data;
}

/**
 * Create a new task
 */
async function createTask({
  title,
  description,
  priority = 'medium',
  status = 'todo',
  dueDate,
  tags,
  projectId
}) {
  const data = {
    title,
    priority,
    status,
    ...(description && { description }),
    ...(dueDate && { due_date: dueDate }),
    ...(tags && { tags }),
    ...(projectId && { project_id: projectId })
  };
  
  const response = await client.post('/tasks', data);
  return response.data;
}

/**
 * Get a specific task
 */
async function getTask(taskId) {
  const response = await client.get(`/tasks/${taskId}`);
  return response.data;
}

/**
 * Update task fields
 */
async function updateTask(taskId, updates) {
  const response = await client.patch(`/tasks/${taskId}`, updates);
  return response.data;
}

/**
 * Mark task as completed
 */
async function completeTask(taskId) {
  const completedAt = new Date().toISOString();
  return updateTask(taskId, {
    status: 'completed',
    completed_at: completedAt
  });
}

/**
 * Delete a task
 */
async function deleteTask(taskId) {
  await client.delete(`/tasks/${taskId}`);
  return true;
}

/**
 * Batch update multiple tasks
 */
async function batchUpdateTasks(taskIds, updates) {
  const response = await client.post('/tasks/batch', {
    task_ids: taskIds,
    updates
  });
  return response.data;
}

// ========== PROJECTS ==========

/**
 * List all projects
 */
async function listProjects(status = 'active') {
  const response = await client.get('/projects', {
    params: { status }
  });
  return response.data;
}

/**
 * Create a new project
 */
async function createProject({ name, description, color }) {
  const data = { name };
  if (description) data.description = description;
  if (color) data.color = color;
  
  const response = await client.post('/projects', data);
  return response.data;
}

// ========== USER ==========

/**
 * Get current user info
 */
async function getUser() {
  const response = await client.get('/user');
  return response.data;
}

// ========== EXAMPLE USAGE ==========

/**
 * Basic usage example
 */
async function exampleBasicUsage() {
  try {
    // Get user info
    const user = await getUser();
    console.log(`Logged in as: ${user.name}`);
    
    // Create a task
    const task = await createTask({
      title: 'Review API documentation',
      description: 'Check for completeness and accuracy',
      priority: 'high',
      tags: ['documentation', 'review']
    });
    console.log(`Created task: ${task.id}`);
    
    // List tasks
    const tasks = await listTasks({ limit: 10 });
    console.log(`Found ${tasks.pagination.total} total tasks`);
    
    // Complete the task
    const completed = await completeTask(task.id);
    console.log(`Task status: ${completed.status}`);
    
  } catch (error) {
    console.error('Error:', error.message);
  }
}

/**
 * Project workflow example
 */
async function exampleProjectWorkflow() {
  try {
    // Create project
    const project = await createProject({
      name: 'Website Redesign',
      description: 'Q2 website overhaul project',
      color: '#3498db'
    });
    console.log(`Created project: ${project.name}`);
    
    // Create tasks
    const tasks = [
      { title: 'Design mockups', priority: 'high' },
      { title: 'Write copy', priority: 'medium' },
      { title: 'Implement frontend', priority: 'high' },
    ];
    
    const taskIds = [];
    for (const taskData of tasks) {
      const task = await createTask({
        ...taskData,
        projectId: project.id,
        tags: ['website', 'redesign']
      });
      taskIds.push(task.id);
      console.log(`  Added task: ${taskData.title}`);
    }
    
    // Complete all in batch
    await batchUpdateTasks(taskIds, { status: 'completed' });
    console.log(`Marked ${taskIds.length} tasks as completed`);
    
  } catch (error) {
    console.error('Error:', error.message);
  }
}

/**
 * Error handling example
 */
async function exampleErrorHandling() {
  try {
    // Try to get non-existent task
    await getTask('task_nonexistent123');
  } catch (error) {
    if (error.response) {
      const { status, data } = error.response;
      
      if (status === 404) {
        console.log(`Task not found: ${data.error.message}`);
      } else if (status === 429) {
        const retryAfter = data.error.details.retry_after;
        console.log(`Rate limited. Retry after ${retryAfter} seconds`);
      } else {
        console.log(`API Error ${status}: ${data.error.message}`);
      }
    } else {
      console.log('Network error:', error.message);
    }
  }
}

/**
 * Pagination example - fetch all tasks
 */
async function examplePagination() {
  const allTasks = [];
  let offset = 0;
  const limit = 100;
  
  while (true) {
    const response = await listTasks({ limit, offset });
    allTasks.push(...response.data);
    
    console.log(`Fetched ${response.data.length} tasks (offset: ${offset})`);
    
    if (!response.pagination.has_more) {
      break;
    }
    
    offset += limit;
  }
  
  console.log(`Total tasks fetched: ${allTasks.length}`);
  return allTasks;
}

/**
 * Rate limit handling with retry
 */
async function requestWithRetry(requestFn, maxRetries = 3) {
  for (let attempt = 1; attempt <= maxRetries; attempt++) {
    try {
      return await requestFn();
    } catch (error) {
      if (error.response?.status === 429 && attempt < maxRetries) {
        const retryAfter = error.response.data.error.details.retry_after;
        const waitTime = retryAfter * Math.pow(2, attempt - 1);
        console.log(`Rate limited. Waiting ${waitTime}s before retry ${attempt}...`);
        await new Promise(resolve => setTimeout(resolve, waitTime * 1000));
      } else {
        throw error;
      }
    }
  }
}

// Export for use as module
module.exports = {
  listTasks,
  createTask,
  getTask,
  updateTask,
  completeTask,
  deleteTask,
  batchUpdateTasks,
  listProjects,
  createProject,
  getUser,
  // Examples
  exampleBasicUsage,
  exampleProjectWorkflow,
  exampleErrorHandling,
  examplePagination,
  requestWithRetry
};

// Run examples if called directly
if (require.main === module) {
  console.log('TaskFlow API JavaScript Examples');
  console.log('=' .repeat(40));
  
  // Uncomment to run:
  // exampleBasicUsage();
  // exampleProjectWorkflow();
  // exampleErrorHandling();
  // examplePagination();
  
  console.log('\nExamples loaded. Uncomment function calls to run.');
}
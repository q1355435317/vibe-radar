import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

export async function submitTask(userInput) {
  const { data } = await api.post('/tasks', { user_input: userInput })
  return data
}

export async function getTaskStatus(taskId) {
  const { data } = await api.get(`/tasks/${taskId}`)
  return data
}

export async function getDomainConfig() {
  const { data } = await api.get('/config/domain')
  return data
}

export async function getFullGraph() {
  const { data } = await api.get('/tasks/graph/full')
  return data
}

export default api

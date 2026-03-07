import axios from 'axios'

const apiClient = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

export async function loginService(payload) {
  const response = await apiClient.post('/auth/login', payload)
  return response.data
}

export async function signupService(payload) {
  const response = await apiClient.post('/auth/signup', payload)
  return response.data
}

export async function logoutService(token) {
  const response = await apiClient.post(
    '/auth/logout',
    {},
    {
      headers: {
        Authorization: `Bearer ${token}`
      }
    }
  )
  return response.data
}

const AUTH_TOKEN_KEY = 'qr_service_access_token'

export function getAuthToken() {
  return window.localStorage.getItem(AUTH_TOKEN_KEY) || ''
}

export function setAuthToken(token) {
  window.localStorage.setItem(AUTH_TOKEN_KEY, token)
}

export function clearAuth() {
  window.localStorage.removeItem(AUTH_TOKEN_KEY)
}

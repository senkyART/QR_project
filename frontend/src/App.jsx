import { useEffect, useMemo, useState } from 'react'
import { loginService, logoutService, signupService } from './lib/api'
import { clearAuth, getAuthToken, setAuthToken } from './lib/authStorage'
import HomePage from './pages/HomePage'

function App() {
  const [token, setToken] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  useEffect(() => {
    const storedToken = getAuthToken()
    if (storedToken) {
      setToken(storedToken)
    }
  }, [])

  const isConnected = useMemo(() => Boolean(token), [token])

  const connect = async ({ email, password }) => {
    setLoading(true)
    setError('')
    setSuccess('')

    try {
      const authResponse = await loginService({ email, password })
      setAuthToken(authResponse.access_token)
      setToken(authResponse.access_token)
      setSuccess('Service connected successfully.')
    } catch (connectError) {
      const message =
        connectError?.response?.data?.detail ||
        connectError?.message ||
        'Unable to connect service right now.'
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  const signup = async ({ category, email, name, password }) => {
    setLoading(true)
    setError('')
    setSuccess('')

    try {
      const authResponse = await signupService({
        name,
        email,
        password,
        category
      })
      setAuthToken(authResponse.access_token)
      setToken(authResponse.access_token)
      setSuccess('Account created and connected successfully.')
    } catch (signupError) {
      const message =
        signupError?.response?.data?.detail ||
        signupError?.message ||
        'Unable to create service account right now.'
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  const logout = async () => {
    setLoading(true)
    setError('')
    setSuccess('')

    try {
      if (token) {
        await logoutService(token)
      }
      clearAuth()
      setToken('')
      setSuccess('Service logged out.')
    } catch (logoutError) {
      // Force local logout even if API call fails.
      clearAuth()
      setToken('')
      const message =
        logoutError?.response?.data?.detail ||
        logoutError?.message ||
        'Logged out locally, but server logout failed.'
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <HomePage
      connect={connect}
      error={error}
      isConnected={isConnected}
      loading={loading}
      logout={logout}
      signup={signup}
      success={success}
      token={token}
    />
  )
}

export default App

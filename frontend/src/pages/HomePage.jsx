import { useState } from 'react'

function HomePage({
  connect,
  error,
  isConnected,
  loading,
  logout,
  signup,
  success,
  token
}) {
  const [mode, setMode] = useState('login')
  const [form, setForm] = useState({
    name: '',
    email: '',
    password: '',
    category: 'other'
  })

  const onInputChange = (event) => {
    const { name, value } = event.target
    setForm((prevForm) => ({ ...prevForm, [name]: value }))
  }

  const onSubmit = async (event) => {
    event.preventDefault()
    if (mode === 'signup') {
      await signup(form)
      return
    }

    await connect({ email: form.email, password: form.password })
  }

  return (
    <main className="page-shell">
      <section className="orb orb-one" />
      <section className="orb orb-two" />

      <div className="home-card">
        <p className="eyebrow">QR QUEUE SYSTEM</p>
        <h1>Service Home</h1>
        <p className="subtitle">
          Connect your service account to manage queues in real time.
        </p>

        {success ? <div className="alert alert-success">{success}</div> : null}
        {error ? <div className="alert alert-error">{error}</div> : null}

        {!isConnected ? (
          <form className="connect-form" onSubmit={onSubmit}>
            <div className="mode-toggle" role="tablist" aria-label="Authentication mode">
              <button
                type="button"
                className={mode === 'login' ? 'mode-btn mode-btn-active' : 'mode-btn'}
                onClick={() => setMode('login')}
                disabled={loading}
              >
                Login
              </button>
              <button
                type="button"
                className={mode === 'signup' ? 'mode-btn mode-btn-active' : 'mode-btn'}
                onClick={() => setMode('signup')}
                disabled={loading}
              >
                Sign Up
              </button>
            </div>

            {mode === 'signup' ? (
              <>
                <label htmlFor="name">Service Name</label>
                <input
                  id="name"
                  name="name"
                  onChange={onInputChange}
                  placeholder="Bank Paris Central"
                  required
                  type="text"
                  value={form.name}
                />

                <label htmlFor="category">Category</label>
                <select
                  id="category"
                  name="category"
                  onChange={onInputChange}
                  required
                  value={form.category}
                >
                  <option value="bank">Bank</option>
                  <option value="hotel">Hotel</option>
                  <option value="hospital">Hospital</option>
                  <option value="pharmacie">Pharmacie</option>
                  <option value="other">Other</option>
                </select>
              </>
            ) : null}

            <label htmlFor="email">Service Email</label>
            <input
              autoComplete="email"
              id="email"
              name="email"
              onChange={onInputChange}
              placeholder="service@example.com"
              required
              type="email"
              value={form.email}
            />

            <label htmlFor="password">Password</label>
            <input
              autoComplete="current-password"
              id="password"
              name="password"
              onChange={onInputChange}
              placeholder="Enter password"
              required
              type="password"
              value={form.password}
            />

            <button className="btn-primary" disabled={loading} type="submit">
              {loading
                ? mode === 'signup'
                  ? 'Creating account...'
                  : 'Connecting...'
                : mode === 'signup'
                  ? 'Create Account'
                  : 'Connect Service'}
            </button>
          </form>
        ) : (
          <div className="connected-panel">
            <p className="status-chip">Connected</p>
            <p className="token-label">Active Access Token</p>
            <p className="token-preview">{token}</p>

            <button className="btn-secondary" disabled={loading} onClick={logout} type="button">
              {loading ? 'Logging out...' : 'Logout'}
            </button>
          </div>
        )}
      </div>
    </main>
  )
}

export default HomePage

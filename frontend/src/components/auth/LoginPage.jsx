import { useState } from 'react'
import { Navigate, useNavigate, Link } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { isValidEmail } from '../../utils/validators'
import SEO from '../common/SEO'

const LoginPage = () => {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [oauthLoading, setOauthLoading] = useState({ google: false })
  const navigate = useNavigate()
  const { user, signIn, signInWithGoogle } = useAuth()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    // Validate email format
    if (!isValidEmail(email)) {
      setError('Enter a valid email address')
      return
    }

    // Validate password is not empty
    if (!password) {
      setError('Enter your password')
      return
    }

    setLoading(true)

    try {
      await signIn(email, password)
      navigate('/')
    } catch (err) {
      // Handle specific error messages
      const errorMessage = err.message || 'Failed to login'
      if (errorMessage.includes('Invalid login credentials')) {
        setError('Wrong email or password')
      } else if (errorMessage.includes('Email not confirmed')) {
        setError('Confirm your email first, the link is in your inbox')
      } else {
        setError(errorMessage)
      }
    } finally {
      setLoading(false)
    }
  }

  const handleOAuthLogin = async (provider) => {
    setError('')
    setOauthLoading(prev => ({ ...prev, [provider]: true }))

    try {
      if (provider === 'google') {
        await signInWithGoogle()
      }
      navigate('/')
    } catch (err) {
      const errorMessage = err.message || `Failed to login with ${provider}`
      setError(errorMessage)
    } finally {
      setOauthLoading(prev => ({ ...prev, [provider]: false }))
    }
  }

  if (user) {
    return <Navigate to="/" replace />
  }

  return (
    <>
      <SEO 
        title="Login - XaNote Gym Tracker"
        description="Sign in to your XaNote account to access your workout logs, exercise templates, and fitness progress tracking."
        url="/login"
        noIndex={true}
      />
      <div className="auth-card">
        <span className="nav-brand">XaNote</span>
        <h1>Log in</h1>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              id="email"
              className="field"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              disabled={loading || oauthLoading.google}
              autoComplete="email"
            />
          </div>
          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              className="field"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              disabled={loading || oauthLoading.google}
              autoComplete="current-password"
            />
          </div>
          {error && <p className="error-message" role="alert">{error}</p>}
          <button type="submit" className="btn btn-primary" disabled={loading || oauthLoading.google}>
            {loading ? 'Logging in…' : 'Log in'}
          </button>
        </form>

        <button
          type="button"
          className="btn"
          onClick={() => handleOAuthLogin('google')}
          disabled={loading || oauthLoading.google}
        >
          {oauthLoading.google ? 'Opening Google…' : 'Continue with Google'}
        </button>

        <p><Link to="/forgot-password">Forgot your password?</Link></p>
        <p>No account yet? <Link to="/register">Register</Link></p>
      </div>
    </>
  )
}

export default LoginPage

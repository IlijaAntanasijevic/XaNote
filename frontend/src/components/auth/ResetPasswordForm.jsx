import { useState, useEffect } from 'react'
import { useNavigate, useSearchParams, Link } from 'react-router-dom'
import api from '../../lib/api'

const ResetPasswordForm = () => {
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)
  const [tokenValid, setTokenValid] = useState(null)
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  
  const token = searchParams.get('token')

  useEffect(() => {
    // Validate token on component mount
    const validateToken = async () => {
      if (!token) {
        setError('This link has expired or was already used.')
        setTokenValid(false)
        return
      }

      try {
        await api.post('/api/auth/validate-reset-token', { token })
        setTokenValid(true)
      } catch (err) {
        const errorMessage = err.response?.data?.detail || 'Invalid or expired reset link'
        setError(errorMessage)
        setTokenValid(false)
      }
    }

    validateToken()
  }, [token])

  const validatePassword = (password) => {
    if (password.length < 8) {
      return 'Use at least 8 characters'
    }
    if (!/(?=.*[a-z])/.test(password)) {
      return 'Add a lower case letter'
    }
    if (!/(?=.*[A-Z])/.test(password)) {
      return 'Add an upper case letter'
    }
    if (!/(?=.*\d)/.test(password)) {
      return 'Add a number'
    }
    return null
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    // Validate password strength
    const passwordError = validatePassword(password)
    if (passwordError) {
      setError(passwordError)
      return
    }

    // Validate password confirmation
    if (password !== confirmPassword) {
      setError('The passwords don\'t match')
      return
    }

    setLoading(true)

    try {
      const response = await api.post('/api/auth/reset-password', {
        token,
        password
      })
      
      setSuccess(true)
      
      // Redirect to login after 3 seconds
      setTimeout(() => {
        navigate('/login')
      }, 3000)
    } catch (err) {
      const errorMessage = err.response?.data?.detail || 'Failed to reset password'
      setError(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  if (tokenValid === null) {
    return (
      <div className="auth-card">
        <span className="nav-brand">XaNote</span>
        <p>Checking your link…</p>
      </div>
    )
  }

  if (tokenValid === false) {
    return (
      <div className="auth-card">
        <span className="nav-brand">XaNote</span>
        <h1>This link doesn&apos;t work</h1>
        <p className="error-message">{error}</p>
        <Link to="/forgot-password" className="btn btn-primary">Request a new link</Link>
        <p><Link to="/login">Back to login</Link></p>
      </div>
    )
  }

  if (success) {
    return (
      <div className="auth-card">
        <span className="nav-brand">XaNote</span>
        <h1>Password changed</h1>
        <p>Taking you to login.</p>
        <Link to="/login" className="btn btn-primary">Log in now</Link>
      </div>
    )
  }

  return (
    <div className="auth-card">
      <span className="nav-brand">XaNote</span>
      <h1>Set a new password</h1>

      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="password">New password</label>
          <input
            id="password"
            className="field"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            disabled={loading}
            autoComplete="new-password"
          />
          <p className="form-hint">At least 8 characters, with upper and lower case letters and a number</p>
        </div>
        <div className="form-group">
          <label htmlFor="confirmPassword">Repeat new password</label>
          <input
            id="confirmPassword"
            className="field"
            type="password"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            required
            disabled={loading}
            autoComplete="new-password"
          />
        </div>
        {error && <p className="error-message" role="alert">{error}</p>}
        <button type="submit" className="btn btn-primary" disabled={loading || !password || !confirmPassword}>
          {loading ? 'Saving…' : 'Save password'}
        </button>
      </form>

      <p><Link to="/login">Back to login</Link></p>
    </div>
  )
}

export default ResetPasswordForm

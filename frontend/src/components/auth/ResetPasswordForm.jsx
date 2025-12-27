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
        setError('Reset link expired! Time to request a fresh one!')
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
      return 'Password too short! Pump it up to at least 8 characters!'
    }
    if (!/(?=.*[a-z])/.test(password)) {
      return 'Password needs lowercase power! Add some small letters!'
    }
    if (!/(?=.*[A-Z])/.test(password)) {
      return 'Password needs uppercase strength! Add some capital letters!'
    }
    if (!/(?=.*\d)/.test(password)) {
      return 'Password needs some numbers! Add digits for extra strength!'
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
      setError('Password mismatch! Make sure both reps are identical!')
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

  // Loading state while validating token
  if (tokenValid === null) {
    return (
      <div className="auth-container">
        <div className="auth-card">
          <h1>Validating Reset Link...</h1>
          <div className="loading-spinner"></div>
        </div>
      </div>
    )
  }

  // Invalid token state
  if (tokenValid === false) {
    return (
      <div className="auth-container">
        <div className="auth-card">
          <h1>Invalid Reset Link</h1>
          <div className="error-message">
            <p>{error}</p>
          </div>
          <div className="form-actions">
            <Link to="/forgot-password" className="link-button">
              Request New Reset Link
            </Link>
            <Link to="/login" className="auth-link">
              Back to Login
            </Link>
          </div>
        </div>
      </div>
    )
  }

  // Success state
  if (success) {
    return (
      <div className="auth-container">
        <div className="auth-card">
          <h1>Password Reset Successful</h1>
          <div className="success-message">
            <p>Your password has been successfully reset.</p>
            <p>You will be redirected to the login page in a few seconds...</p>
          </div>
          <div className="form-actions">
            <Link to="/login" className="link-button">
              Go to Login Now
            </Link>
          </div>
        </div>
      </div>
    )
  }

  // Reset password form
  return (
    <div className="auth-container">
      <div className="auth-card">
        <h1>Set New Password</h1>
        <p className="auth-description">
          Enter your new password below.
        </p>
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="password">New Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              disabled={loading}
              autoComplete="new-password"
              placeholder="Enter new password"
            />
            <div className="password-requirements">
              <small>
                Password must be at least 8 characters and contain uppercase, lowercase, and numbers
              </small>
            </div>
          </div>
          
          <div className="form-group">
            <label htmlFor="confirmPassword">Confirm New Password</label>
            <input
              id="confirmPassword"
              type="password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              required
              disabled={loading}
              autoComplete="new-password"
              placeholder="Confirm new password"
            />
          </div>
          
          {error && <div className="error-message">{error}</div>}
          
          <button type="submit" disabled={loading || !password || !confirmPassword}>
            {loading ? 'Resetting...' : 'Reset Password'}
          </button>
        </form>
        
        <div className="form-actions">
          <Link to="/login" className="auth-link">
            Back to Login
          </Link>
        </div>
      </div>
    </div>
  )
}

export default ResetPasswordForm
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { isValidEmail } from '../../utils/validators'
import api from '../../lib/api'

const ForgotPasswordForm = () => {
  const [email, setEmail] = useState('')
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [submitted, setSubmitted] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setMessage('')

    // Validate email format
    if (!isValidEmail(email)) {
      setError('That email format needs work! Fix your technique and try again!')
      return
    }

    setLoading(true)

    try {
      const response = await api.post('/api/auth/forgot-password', { email })
      setMessage(response.data.message || 'Password reset link sent to your email')
      setSubmitted(true)
    } catch (err) {
      const errorMessage = err.response?.data?.detail || 'Failed to send reset email'
      setError(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  if (submitted) {
    return (
      <div className="auth-container">
        <div className="auth-card">
          <h1>Check Your Email</h1>
          <div className="success-message">
            <p>{message}</p>
            <p>If you don't see the email, check your spam folder.</p>
          </div>
          <div className="form-actions">
            <Link to="/login" className="link-button">
              Back to Login
            </Link>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h1>Reset Password</h1>
        <p className="auth-description">
          Enter your email address and we'll send you a link to reset your password.
        </p>
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="email">Email Address</label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              disabled={loading}
              autoComplete="email"
              placeholder="Enter your email address"
            />
          </div>
          
          {error && <div className="error-message">{error}</div>}
          
          <button type="submit" disabled={loading || !email}>
            {loading ? 'Sending...' : 'Send Reset Link'}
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

export default ForgotPasswordForm
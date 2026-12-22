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
      setError('Enter a valid email address')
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
      <div className="auth-card">
        <span className="nav-brand">XaNote</span>
        <h1>Check your email</h1>
        <p>{message}</p>
        <p>If it isn&apos;t there, look in the spam folder.</p>
        <Link to="/login" className="btn btn-primary">Back to login</Link>
      </div>
    )
  }

  return (
    <div className="auth-card">
      <span className="nav-brand">XaNote</span>
      <h1>Reset password</h1>
      <p>We&apos;ll email you a link to set a new one.</p>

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
            disabled={loading}
            autoComplete="email"
          />
        </div>
        {error && <p className="error-message" role="alert">{error}</p>}
        <button type="submit" className="btn btn-primary" disabled={loading || !email}>
          {loading ? 'Sending…' : 'Send link'}
        </button>
      </form>

      <p><Link to="/login">Back to login</Link></p>
    </div>
  )
}

export default ForgotPasswordForm

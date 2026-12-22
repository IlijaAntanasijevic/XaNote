import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { isValidEmail, validatePassword } from '../../utils/validators'

const RegisterPage = () => {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState(false)
  const auth = useAuth()
  const { signUp } = auth || {}

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setSuccess(false)

    // Validate email format
    if (!isValidEmail(email)) {
      setError('Enter a valid email address')
      return
    }

    // Validate password
    const passwordValidation = validatePassword(password)
    if (!passwordValidation.isValid) {
      setError(passwordValidation.message)
      return
    }

    // Check password confirmation
    if (password !== confirmPassword) {
      setError('The passwords don\'t match')
      return
    }

    setLoading(true)

    try {
      if (!signUp) {
        throw new Error('Registration is unavailable. Refresh and try again.')
      }
      
      await signUp(email, password)
      setSuccess(true)
      // Don't redirect automatically - user needs to confirm email
    } catch (err) {
      // Handle specific error messages
      const errorMessage = err.message || 'Failed to register'
      if (errorMessage.includes('already registered')) {
        setError('This email already has an account. Log in instead.')
      } else if (errorMessage.includes('invalid email')) {
        setError('Enter a valid email address')
      } else {
        setError(errorMessage)
      }
    } finally {
      setLoading(false)
    }
  }

  if (success) {
    return (
      <div className="auth-card">
        <span className="nav-brand">XaNote</span>
        <h1>Check your email</h1>
        <p>We sent a confirmation link to <strong>{email}</strong>. Open it, then log in.</p>
        <p>If it isn&apos;t there, look in the spam folder.</p>
        <Link to="/login" className="btn btn-primary">Go to login</Link>
      </div>
    )
  }

  return (
    <div className="auth-card">
      <span className="nav-brand">XaNote</span>
      <h1>Register</h1>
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
        <div className="form-group">
          <label htmlFor="password">Password</label>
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
        </div>
        <div className="form-group">
          <label htmlFor="confirmPassword">Repeat password</label>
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
        <button type="submit" className="btn btn-primary" disabled={loading}>
          {loading ? 'Registering…' : 'Register'}
        </button>
      </form>
      <p>Already have an account? <Link to="/login">Log in</Link></p>
    </div>
  )
}

export default RegisterPage

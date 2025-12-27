import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { isValidEmail, validatePassword } from '../../utils/validators'

const RegisterPage = () => {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState(false)
  const navigate = useNavigate()
  const auth = useAuth()
  const { signUp } = auth || {}

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setSuccess(false)

    // Validate email format
    if (!isValidEmail(email)) {
      setError('That email format needs work! Fix your technique and try again!')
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
      setError('Password mismatch! Make sure both reps are identical!')
      return
    }

    setLoading(true)

    try {
      if (!signUp) {
        throw new Error('Gym systems offline! Please refresh and try again.')
      }
      
      await signUp(email, password)
      setSuccess(true)
      // Don't redirect automatically - user needs to confirm email
    } catch (err) {
      // Handle specific error messages
      const errorMessage = err.message || 'Failed to register'
      if (errorMessage.includes('already registered')) {
        setError('That email is already in our system! Ready to log in instead?')
      } else if (errorMessage.includes('invalid email')) {
        setError('That email format needs work! Fix your technique and try again!')
      } else {
        setError(errorMessage)
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h1>Register</h1>
        {success ? (
          <div className="success-message">
            <h2>Check Your Email!</h2>
            <p>We've sent a confirmation link to <strong>{email}</strong></p>
            <p>Please click the link in the email to confirm your account before logging in.</p>
            <p className="note">Didn't receive the email? Check your spam folder.</p>
            <Link to="/login" className="btn-link">Go to Login</Link>
          </div>
        ) : (
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label htmlFor="email">Email</label>
              <input
                id="email"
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
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                disabled={loading}
                autoComplete="new-password"
              />
            </div>
            <div className="form-group">
              <label htmlFor="confirmPassword">Confirm Password</label>
              <input
                id="confirmPassword"
                type="password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                required
                disabled={loading}
                autoComplete="new-password"
              />
            </div>
            {error && <div className="error-message">{error}</div>}
            <button type="submit" disabled={loading}>
              {loading ? 'Registering...' : 'Register'}
            </button>
          </form>
        )}
        <p className="auth-link">
          Already have an account? <Link to="/login">Login</Link>
        </p>
      </div>
    </div>
  )
}

export default RegisterPage

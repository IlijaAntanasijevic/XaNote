import { Link, NavLink, useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import ServerStatus from './ServerStatus'

const LINKS = [
  ['/exercises', 'Exercises'],
  ['/templates', 'Templates'],
  ['/session', 'Workout'],
  ['/progress', 'Progress'],
]

const Navigation = () => {
  const { user, signOut } = useAuth()
  const navigate = useNavigate()
  const { pathname } = useLocation()

  const handleLogout = async () => {
    try {
      await signOut()
      navigate('/login')
    } catch (error) {
      console.error('Error logging out:', error)
    }
  }

  if (!user) return null

  // NavLink marks the current page with the "active" class and aria-current
  const links = LINKS.map(([path, label]) => (
    <NavLink key={path} to={path}>{label}</NavLink>
  ))

  return (
    <>
      <ServerStatus />
      <header className={`top-bar ${pathname === '/session' ? 'on-workout' : ''}`}>
        <Link to="/session" className="nav-brand">XaNote</Link>
        <nav className="nav-links">{links}</nav>
        <span className="user-email">{user.email}</span>
        <button onClick={handleLogout} className="logout-btn">
          Log out
        </button>
      </header>

      <nav className="bottom-nav">{links}</nav>
    </>
  )
}

export default Navigation

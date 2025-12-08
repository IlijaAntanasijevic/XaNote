import { Link, useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { useState } from 'react'

const Navigation = () => {
  const { user, signOut } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [menuOpen, setMenuOpen] = useState(false)

  const handleLogout = async () => {
    try {
      await signOut()
      navigate('/login')
    } catch (error) {
      console.error('Error logging out:', error)
    }
  }

  const toggleMenu = () => {
    setMenuOpen(!menuOpen)
  }

  const closeMenu = () => {
    setMenuOpen(false)
  }

  const isActive = (path) => {
    return location.pathname === path
  }

  if (!user) return null

  return (
    <>
      {/* Desktop Navigation */}
      <nav className="navigation desktop-nav">
        <div className="nav-brand">
          <Link to="/">XaNote</Link>
        </div>
        <ul className="nav-links">
          <li>
            <Link to="/exercises">Exercises</Link>
          </li>
          <li>
            <Link to="/templates">Templates</Link>
          </li>
          <li>
            <Link to="/session">Workout</Link>
          </li>
          <li>
            <Link to="/progress">Progress</Link>
          </li>
        </ul>
        <div className="nav-actions">
          <span className="user-email">{user.email}</span>
          <button onClick={handleLogout} className="logout-btn">
            Logout
          </button>
        </div>
      </nav>

      {/* Mobile Top Bar */}
      <nav className="mobile-top-bar">
        <div className="nav-brand">
          <Link to="/">XaNote</Link>
        </div>
        <button 
          className="hamburger-btn" 
          onClick={toggleMenu}
          aria-label="Toggle menu"
        >
          <span></span>
          <span></span>
          <span></span>
        </button>
      </nav>

      {/* Mobile Menu Overlay */}
      {menuOpen && (
        <div className="mobile-menu-overlay" onClick={closeMenu}>
          <div className="mobile-menu" onClick={(e) => e.stopPropagation()}>
            <div className="mobile-menu-header">
              <span className="user-email">{user.email}</span>
              <button className="close-menu-btn" onClick={closeMenu}>×</button>
            </div>
            <ul className="mobile-menu-links">
              <li>
                <Link to="/" onClick={closeMenu}>Home</Link>
              </li>
              <li>
                <Link to="/exercises" onClick={closeMenu}>Exercises</Link>
              </li>
              <li>
                <Link to="/templates" onClick={closeMenu}>Templates</Link>
              </li>
              <li>
                <Link to="/session" onClick={closeMenu}>Workout</Link>
              </li>
              <li>
                <Link to="/progress" onClick={closeMenu}>Progress</Link>
              </li>
            </ul>
            <button onClick={handleLogout} className="mobile-logout-btn">
              Logout
            </button>
          </div>
        </div>
      )}

      {/* Mobile Bottom Navigation */}
      <nav className="mobile-bottom-nav">
        <Link 
          to="/exercises" 
          className={`nav-item ${isActive('/exercises') ? 'active' : ''}`}
        >
          <span className="nav-icon">💪</span>
          <span className="nav-label">Exercises</span>
        </Link>
        <Link 
          to="/templates" 
          className={`nav-item ${isActive('/templates') ? 'active' : ''}`}
        >
          <span className="nav-icon">📋</span>
          <span className="nav-label">Templates</span>
        </Link>
        <Link 
          to="/session" 
          className={`nav-item ${isActive('/session') ? 'active' : ''}`}
        >
          <span className="nav-icon">🏋️</span>
          <span className="nav-label">Workout</span>
        </Link>
        <Link 
          to="/progress" 
          className={`nav-item ${isActive('/progress') ? 'active' : ''}`}
        >
          <span className="nav-icon">📊</span>
          <span className="nav-label">Progress</span>
        </Link>
      </nav>
    </>
  )
}

export default Navigation

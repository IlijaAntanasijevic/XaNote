import { Link } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'

const HomePage = () => {
  const { user } = useAuth()

  return (
    <div className="home-container">
      <h1>Welcome to XaNote</h1>
      <p>Your minimalist workout logging companion</p>
      
      {user && (
        <div className="home-actions">
          <Link to="/session" className="primary-btn">
            Start Workout
          </Link>
          <div className="quick-links">
            <Link to="/exercises">Manage Exercises</Link>
            <Link to="/templates">Workout Templates</Link>
            <Link to="/progress">View Progress</Link>
          </div>
        </div>
      )}
    </div>
  )
}

export default HomePage

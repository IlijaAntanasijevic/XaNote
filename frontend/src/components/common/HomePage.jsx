import { Link } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import SEO from './SEO'

const HomePage = () => {
  const { user } = useAuth()

  return (
    <>
      <SEO 
        title="XaNote - Smart Gym Tracker & Workout Logger"
        description="Track your workouts, monitor progress, and achieve your fitness goals with XaNote. The smart gym tracker that helps you log exercises, create templates, and visualize your fitness journey."
        url="/"
      />
      <div className="home-container">
        {user ? (
          // Authenticated user view
          <>
            <h1>Welcome back to XaNote</h1>
            <p>Your minimalist workout logging companion</p>
            
            <div className="home-actions">
              <Link to="/session" className="btn btn-primary">
                Start Workout
              </Link>
              <div className="quick-links">
                <Link to="/exercises">Manage Exercises</Link>
                <Link to="/templates">Workout Templates</Link>
                <Link to="/progress">View Progress</Link>
              </div>
            </div>
          </>
        ) : (
          // Public landing page
          <>
            <header className="hero-section">
              <h1>XaNote - Smart Gym Tracker</h1>
              <p className="hero-subtitle">
                Track your workouts, monitor progress, and achieve your fitness goals with our minimalist workout logging companion.
              </p>
              <div className="cta-buttons">
                <Link to="/register" className="primary-btn">Get Started Free</Link>
                <Link to="/login" className="secondary-btn">Sign In</Link>
              </div>
            </header>

            <section className="features-section">
              <h2>Why Choose XaNote?</h2>
              <div className="features-grid">
                <div className="feature">
                  <h3>🏋️ Exercise Tracking</h3>
                  <p>Log your workouts with our comprehensive exercise database. Track sets, reps, and weights effortlessly.</p>
                </div>
                <div className="feature">
                  <h3>📊 Progress Monitoring</h3>
                  <p>Visualize your fitness journey with detailed progress charts and performance analytics.</p>
                </div>
                <div className="feature">
                  <h3>📝 Workout Templates</h3>
                  <p>Create and save custom workout templates for consistent training routines.</p>
                </div>
                <div className="feature">
                  <h3>📱 Simple & Clean</h3>
                  <p>Minimalist design focused on what matters - your workouts and progress.</p>
                </div>
              </div>
            </section>

            <section className="benefits-section">
              <h2>Start Your Fitness Journey Today</h2>
              <p>Join thousands of fitness enthusiasts who trust XaNote to track their progress and achieve their goals.</p>
              <Link to="/register" className="primary-btn">Create Free Account</Link>
            </section>
          </>
        )}
      </div>
    </>
  )
}

export default HomePage

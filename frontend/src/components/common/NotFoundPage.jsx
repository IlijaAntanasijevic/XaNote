import { Link } from 'react-router-dom'
import SEO from './SEO'

const NotFoundPage = () => {
  return (
    <>
      <SEO 
        title="Page Not Found - XaNote"
        description="The page you're looking for doesn't exist. Return to XaNote to continue tracking your workouts."
        noIndex={true}
      />
      <div className="not-found-container" style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '60vh',
        textAlign: 'center',
        padding: '2rem'
      }}>
        <h1 style={{ fontSize: '4rem', margin: '0', color: '#4f46e5' }}>404</h1>
        <h2 style={{ fontSize: '1.5rem', margin: '1rem 0', color: '#374151' }}>
          Page Not Found
        </h2>
        <p style={{ fontSize: '1rem', color: '#6b7280', marginBottom: '2rem' }}>
          The page you're looking for doesn't exist or has been moved.
        </p>
        <Link 
          to="/" 
          className="primary-btn"
          style={{
            backgroundColor: '#4f46e5',
            color: 'white',
            padding: '0.75rem 1.5rem',
            borderRadius: '0.5rem',
            textDecoration: 'none',
            fontSize: '1rem',
            fontWeight: '500'
          }}
        >
          Back to Home
        </Link>
      </div>
    </>
  )
}

export default NotFoundPage
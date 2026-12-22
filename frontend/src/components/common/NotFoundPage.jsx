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
      <div className="state">
        <h1>Page not found</h1>
        <p>It was moved, or the address is wrong.</p>
        <Link to="/" className="btn btn-primary">Go to workout</Link>
      </div>
    </>
  )
}

export default NotFoundPage

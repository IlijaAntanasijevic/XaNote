import { Helmet } from 'react-helmet-async'

const SEO = ({ 
  title = "XaNote - Smart Gym Tracker & Workout Logger",
  description = "Track your workouts, monitor progress, and achieve your fitness goals with XaNote. The smart gym tracker that helps you log exercises, create templates, and visualize your fitness journey.",
  keywords = "gym tracker, workout logger, fitness app, exercise tracker, workout planner, gym log, fitness progress, strength training, workout templates, exercise database",
  image = "https://xa-note.vercel.app/og-image.jpg",
  url = "https://xa-note.vercel.app/",
  type = "website",
  noIndex = false
}) => {
  const siteUrl = "https://xa-note.vercel.app"
  const fullUrl = url.startsWith('http') ? url : `${siteUrl}${url}`
  const fullImage = image.startsWith('http') ? image : `${siteUrl}${image}`

  return (
    <Helmet>
      {/* Primary Meta Tags */}
      <title>{title}</title>
      <meta name="title" content={title} />
      <meta name="description" content={description} />
      <meta name="keywords" content={keywords} />
      
      {/* Canonical URL */}
      <link rel="canonical" href={fullUrl} />
      
      {/* Robots */}
      {noIndex && <meta name="robots" content="noindex, nofollow" />}
      
      {/* Open Graph / Facebook */}
      <meta property="og:type" content={type} />
      <meta property="og:url" content={fullUrl} />
      <meta property="og:title" content={title} />
      <meta property="og:description" content={description} />
      <meta property="og:image" content={fullImage} />
      <meta property="og:site_name" content="XaNote" />
      
      {/* Twitter */}
      <meta property="twitter:card" content="summary_large_image" />
      <meta property="twitter:url" content={fullUrl} />
      <meta property="twitter:title" content={title} />
      <meta property="twitter:description" content={description} />
      <meta property="twitter:image" content={fullImage} />
    </Helmet>
  )
}

export default SEO
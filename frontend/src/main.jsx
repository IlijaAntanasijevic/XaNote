import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './theme.css'
import './index.css'

// StrictMode causes duplicate API calls in development (this is intentional)
// Set to false if duplicate requests are problematic during development
// Note: StrictMode is automatically disabled in production builds
const USE_STRICT_MODE = false

ReactDOM.createRoot(document.getElementById('root')).render(
  USE_STRICT_MODE ? (
    <React.StrictMode>
      <App />
    </React.StrictMode>
  ) : (
    <App />
  )
)

import { BrowserRouter as Router } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import Navigation from './components/common/Navigation'
import ErrorBoundary from './components/common/ErrorBoundary'
import Toast from './components/common/Toast'
import AppRoutes from './routes'
import './App.css'

function App() {
  return (
    <ErrorBoundary>
      <Router>
        <AuthProvider>
          <div className="App">
            <Navigation />
            <main className="main-content">
              <AppRoutes />
            </main>
            <Toast />
          </div>
        </AuthProvider>
      </Router>
    </ErrorBoundary>
  )
}

export default App

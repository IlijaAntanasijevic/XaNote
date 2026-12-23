import { createContext, useContext, useState, useEffect } from 'react'
import { supabase } from '../lib/supabase'
import api from '../lib/api'

const AuthContext = createContext({})

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [session, setSession] = useState(null)

  useEffect(() => {
    // Get initial session
    supabase.auth.getSession().then(({ data: { session } }) => {
      setSession(session)
      setUser(session?.user ?? null)
      setLoading(false)
      
      // Store token for API calls
      if (session?.access_token) {
        localStorage.setItem('access_token', session.access_token)
      }
    })

    // Listen for auth changes and handle token refresh
    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange((_event, session) => {
      setSession(session)
      setUser(session?.user ?? null)
      setLoading(false)
      
      // Update token in localStorage on session change (including refresh)
      if (session?.access_token) {
        localStorage.setItem('access_token', session.access_token)
      } else {
        localStorage.removeItem('access_token')
      }
    })

    return () => subscription.unsubscribe()
  }, [])

  const signUp = async (email, password) => {
    try {
      const response = await api.post('/api/auth/register', {
        email,
        password,
      })
      return response.data
    } catch (error) {
      // Handle validation errors from FastAPI
      const detail = error.response?.data?.detail
      
      if (Array.isArray(detail)) {
        // FastAPI validation errors - extract first error message
        const firstError = detail[0]
        const fieldName = firstError.loc?.[firstError.loc.length - 1] || 'field'
        const message = firstError.msg || 'Validation error'
        throw new Error(`${fieldName}: ${message}`)
      } else if (typeof detail === 'string') {
        throw new Error(detail)
      } else {
        throw new Error('Registration failed')
      }
    }
  }

  const signIn = async (email, password) => {
    try {
      const response = await api.post('/api/auth/login', {
        email,
        password,
      })
      
      const { user, session } = response.data
      
      // Before the Supabase session, whose listener replaces them with the full account and its settings
      setUser(user)
      setSession(session)
      
      // Store token for API calls
      if (session?.access_token) {
        localStorage.setItem('access_token', session.access_token)
        
        // Also set Supabase session for compatibility
        await supabase.auth.setSession({
          access_token: session.access_token,
          refresh_token: session.refresh_token,
        })
      }
      
      return response.data
    } catch (error) {
      throw new Error(error.response?.data?.detail || 'Login failed')
    }
  }

  const signOut = async () => {
    const { error } = await supabase.auth.signOut()
    if (error) throw error
    localStorage.removeItem('access_token')
  }

  const signInWithGoogle = async () => {
    try {
      const { data, error } = await supabase.auth.signInWithOAuth({
        provider: 'google',
        options: {
          redirectTo: `${window.location.origin}/`
        }
      })
      
      if (error) throw error
      
      // OAuth flow will redirect, so we don't need to handle the response here
      return data
    } catch (error) {
      throw new Error(error.message || 'Failed to sign in with Google')
    }
  }

  const value = {
    user,
    session,
    loading,
    signUp,
    signIn,
    signOut,
    signInWithGoogle,
  }

  // Debug log to verify functions are defined
  if (import.meta.env.DEV) {
    console.log('AuthContext value:', { 
      hasSignUp: typeof signUp === 'function',
      hasSignIn: typeof signIn === 'function',
      hasSignOut: typeof signOut === 'function',
      hasSignInWithGoogle: typeof signInWithGoogle === 'function'
    })
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

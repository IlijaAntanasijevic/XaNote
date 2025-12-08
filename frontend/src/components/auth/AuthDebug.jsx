import { useAuth } from '../../context/AuthContext'

/**
 * Temporary debug component to verify AuthContext is working
 * Add this to RegisterPage temporarily to debug
 * 
 * Usage in RegisterPage.jsx:
 * import AuthDebug from './AuthDebug'
 * 
 * Then add in the JSX:
 * <AuthDebug />
 */
const AuthDebug = () => {
  const auth = useAuth()
  
  return (
    <div style={{
      position: 'fixed',
      top: '10px',
      right: '10px',
      background: '#1a1a1a',
      color: '#00ff00',
      padding: '15px',
      borderRadius: '8px',
      fontSize: '12px',
      fontFamily: 'monospace',
      zIndex: 9999,
      border: '2px solid #00ff00',
      maxWidth: '300px'
    }}>
      <div style={{ fontWeight: 'bold', marginBottom: '10px', color: '#fff' }}>
        🔍 Auth Context Debug
      </div>
      <div>
        <strong>Context exists:</strong> {auth ? '✅ Yes' : '❌ No'}
      </div>
      <div>
        <strong>signUp exists:</strong> {auth?.signUp ? '✅ Yes' : '❌ No'}
      </div>
      <div>
        <strong>signUp is function:</strong> {typeof auth?.signUp === 'function' ? '✅ Yes' : '❌ No'}
      </div>
      <div>
        <strong>signIn exists:</strong> {auth?.signIn ? '✅ Yes' : '❌ No'}
      </div>
      <div>
        <strong>signOut exists:</strong> {auth?.signOut ? '✅ Yes' : '❌ No'}
      </div>
      <div style={{ marginTop: '10px', paddingTop: '10px', borderTop: '1px solid #333' }}>
        <strong>User:</strong> {auth?.user ? '✅ Logged in' : '❌ Not logged in'}
      </div>
      <div>
        <strong>Loading:</strong> {auth?.loading ? '⏳ Yes' : '✅ No'}
      </div>
      <div style={{ marginTop: '10px', fontSize: '10px', color: '#888' }}>
        If all show ✅, hard refresh browser (Ctrl+Shift+R)
      </div>
    </div>
  )
}

export default AuthDebug

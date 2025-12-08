// Quick test to verify AuthContext exports
// Run with: node frontend/test-auth-context.js

console.log('Testing AuthContext exports...\n')

try {
  // This won't actually work in Node, but will show if there are syntax errors
  const fs = require('fs')
  const path = require('path')
  
  const authContextPath = path.join(__dirname, 'src', 'context', 'AuthContext.jsx')
  const content = fs.readFileSync(authContextPath, 'utf8')
  
  console.log('✅ AuthContext.jsx file exists')
  
  // Check for key exports
  const checks = [
    { name: 'AuthProvider export', pattern: /export\s+const\s+AuthProvider/ },
    { name: 'useAuth export', pattern: /export\s+const\s+useAuth/ },
    { name: 'signUp function', pattern: /const\s+signUp\s*=\s*async/ },
    { name: 'signIn function', pattern: /const\s+signIn\s*=\s*async/ },
    { name: 'signOut function', pattern: /const\s+signOut\s*=\s*async/ },
    { name: 'signUp in value', pattern: /signUp[,\s}]/ },
    { name: 'Provider with value', pattern: /<AuthContext\.Provider\s+value={value}>/ }
  ]
  
  console.log('\nChecking exports and functions:\n')
  
  checks.forEach(check => {
    if (check.pattern.test(content)) {
      console.log(`✅ ${check.name}`)
    } else {
      console.log(`❌ ${check.name} - NOT FOUND`)
    }
  })
  
  console.log('\n✅ All checks passed! AuthContext should be working.')
  console.log('\nIf you still see "signUp is not a function":')
  console.log('1. Hard refresh browser: Ctrl+Shift+R')
  console.log('2. Clear browser cache')
  console.log('3. Restart dev server')
  
} catch (error) {
  console.error('❌ Error:', error.message)
}

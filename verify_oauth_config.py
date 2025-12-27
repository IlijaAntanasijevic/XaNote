#!/usr/bin/env python3
"""
OAuth Configuration Verification Script
Verifies that Google OAuth is properly configured for the Gym Tracker application.
"""

import os
import sys
from pathlib import Path

def check_file_exists(file_path):
    """Check if a file exists."""
    return Path(file_path).exists()

def check_env_variables():
    """Check if OAuth environment variables are set."""
    env_file = Path("backend/.env")
    if not env_file.exists():
        return False, "backend/.env file not found"
    
    with open(env_file, 'r') as f:
        content = f.read()
    
    # Check for Google OAuth variables
    google_client_id = "SUPABASE_AUTH_EXTERNAL_GOOGLE_CLIENT_ID" in content
    google_secret = "SUPABASE_AUTH_EXTERNAL_GOOGLE_SECRET" in content
    
    # Check for placeholder values
    placeholder_vars = []
    if "your_google_client_id_here" in content:
        placeholder_vars.append("SUPABASE_AUTH_EXTERNAL_GOOGLE_CLIENT_ID")
    if "your_google_client_secret_here" in content:
        placeholder_vars.append("SUPABASE_AUTH_EXTERNAL_GOOGLE_SECRET")
    if "replace_with_google_client_id" in content:
        placeholder_vars.append("SUPABASE_AUTH_EXTERNAL_GOOGLE_CLIENT_ID")
    if "replace_with_google_client_secret" in content:
        placeholder_vars.append("SUPABASE_AUTH_EXTERNAL_GOOGLE_SECRET")
    
    if placeholder_vars:
        return False, f"Placeholder values detected: {', '.join(placeholder_vars)}\nPlease replace with actual OAuth credentials"
    
    if not (google_client_id and google_secret):
        missing = []
        if not google_client_id:
            missing.append("SUPABASE_AUTH_EXTERNAL_GOOGLE_CLIENT_ID")
        if not google_secret:
            missing.append("SUPABASE_AUTH_EXTERNAL_GOOGLE_SECRET")
        return False, f"Missing environment variables: {', '.join(missing)}"
    
    return True, "All Google OAuth environment variables are set"

def check_supabase_config():
    """Check if Supabase configuration has Google OAuth enabled."""
    config_file = Path("supabase/config.toml")
    if not config_file.exists():
        return False, "supabase/config.toml file not found"
    
    with open(config_file, 'r') as f:
        content = f.read()
    
    # Check if Google OAuth is enabled
    google_enabled = "[auth.external.google]" in content and "enabled = true" in content
    
    if not google_enabled:
        return False, "Google OAuth provider is not enabled in Supabase config"
    
    return True, "Google OAuth provider is enabled in Supabase config"

def main():
    """Main verification function."""
    print("🚀 OAuth Configuration Verification")
    print("=" * 40)
    
    # Check if .env files exist
    print("\n🔍 Checking .env files...")
    backend_env_exists = check_file_exists("backend/.env")
    frontend_env_exists = check_file_exists("frontend/.env")
    
    if backend_env_exists and frontend_env_exists:
        print("✅ Environment files exist")
    else:
        print("❌ Missing environment files")
        if not backend_env_exists:
            print("   - backend/.env not found")
        if not frontend_env_exists:
            print("   - frontend/.env not found")
        return False
    
    # Check Supabase configuration
    print("\n🔍 Checking Supabase configuration...")
    supabase_ok, supabase_msg = check_supabase_config()
    if supabase_ok:
        print(f"✅ {supabase_msg}")
    else:
        print(f"❌ {supabase_msg}")
        return False
    
    # Check OAuth environment variables
    print("\n🔍 Checking OAuth environment variables...")
    env_ok, env_msg = check_env_variables()
    if env_ok:
        print(f"✅ {env_msg}")
    else:
        print(f"⚠️  {env_msg}")
        return False
    
    print("\n" + "=" * 40)
    print("✅ OAuth configuration verification passed!")
    print("\nNext steps:")
    print("1. Make sure Google OAuth is configured in your Supabase dashboard")
    print("2. Test the Google login button in your application")
    print("3. Check browser console for any OAuth-related errors")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n" + "=" * 40)
        print("❌ OAuth configuration verification failed!")
        print("\nPlease fix the issues above and run this script again.")
        sys.exit(1)
    
    sys.exit(0)
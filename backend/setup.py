"""
Setup script for backend development environment
"""
import subprocess
import sys
import os


def main():
    """Setup the backend development environment"""
    print("Setting up Gym Tracker Backend...")
    
    # Check if virtual environment exists
    venv_path = "venv"
    if not os.path.exists(venv_path):
        print(f"\nCreating virtual environment at {venv_path}...")
        subprocess.run([sys.executable, "-m", "venv", venv_path], check=True)
        print("Virtual environment created successfully!")
    else:
        print(f"\nVirtual environment already exists at {venv_path}")
    
    # Determine the pip path based on OS
    if sys.platform == "win32":
        pip_path = os.path.join(venv_path, "Scripts", "pip.exe")
    else:
        pip_path = os.path.join(venv_path, "bin", "pip")
    
    # Install dependencies
    print("\nInstalling dependencies...")
    subprocess.run([pip_path, "install", "-r", "requirements.txt"], check=True)
    print("Dependencies installed successfully!")
    
    # Check if .env exists
    if not os.path.exists(".env"):
        print("\nCopying .env.example to .env...")
        with open(".env.example", "r") as src, open(".env", "w") as dst:
            dst.write(src.read())
        print("Please update .env with your Supabase credentials!")
    
    print("\n✅ Setup complete!")
    print("\nNext steps:")
    print("1. Activate the virtual environment:")
    if sys.platform == "win32":
        print("   venv\\Scripts\\activate")
    else:
        print("   source venv/bin/activate")
    print("2. Update .env with your Supabase credentials")
    print("3. Run the server: uvicorn main:app --reload")


if __name__ == "__main__":
    main()

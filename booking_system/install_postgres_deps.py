# install_postgres_deps.py - Install PostgreSQL dependencies
import subprocess
import sys

def install_packages():
    """Install required PostgreSQL packages."""
    packages = [
        "psycopg2-binary",      # PostgreSQL adapter (binary version is easier)
        "sqlalchemy",           # Already installed, but ensure latest
        "python-dotenv",        # For .env file support
        "fastapi",              # Web framework
        "uvicorn[standard]",    # ASGI server
    ]
    
    print("Installing PostgreSQL dependencies...")
    print("="*50)
    
    for package in packages:
        print(f"Installing {package}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--upgrade"])
            print(f"✅ {package} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {package}: {e}")
    
    print("\n" + "="*50)
    print("Dependencies installed!")
    print("\nNext steps:")
    print("1. Make sure PostgreSQL is running")
    print("2. Check your .env file has correct DATABASE_URL")
    print("3. Start server: python -m uvicorn app.main:app --reload")

if __name__ == "__main__":
    install_packages()
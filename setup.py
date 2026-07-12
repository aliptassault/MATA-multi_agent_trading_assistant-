"""
Setup script for the trading agents system.
Helps with initial configuration and dependencies.
"""

import os
import sys
import subprocess
from pathlib import Path


def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def check_python_version():
    """Verify Python 3.11+."""
    if sys.version_info < (3, 11):
        print("❌ Python 3.11+ required")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")


def create_env_file():
    """Create .env file if it doesn't exist."""
    env_file = Path(".env")
    
    if env_file.exists():
        print("✓ .env file already exists")
        return
    
    print("Creating .env file from template...")
    
    env_template = Path(".env.example")
    if env_template.exists():
        with open(env_template) as f:
            content = f.read()
        
        with open(env_file, "w") as f:
            f.write(content)
        
        print("✓ .env file created")
        print("\n⚠️  Please edit .env with your API keys:")
        print("   - OPENAI_API_KEY")
        print("   - ALPACA_API_KEY / ALPACA_SECRET_KEY")
        print("   - DATABASE_URL")
        print("   - REDIS_URL")


def install_dependencies():
    """Install Python dependencies."""
    print("Installing dependencies...")
    
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-e", "."],
            check=True,
        )
        print("✓ Dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        sys.exit(1)


def create_directories():
    """Create necessary directories."""
    dirs = [
        "logs",
        "data/raw",
        "data/processed",
        "notebooks",
        "models",
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    print(f"✓ Created {len(dirs)} directories")


def setup_database():
    """Print database setup instructions."""
    print("Database Setup Instructions:")
    print("  1. Install PostgreSQL 14+")
    print("  2. Create database: createdb trading_agents_db")
    print("  3. Update DATABASE_URL in .env with credentials")
    print("  4. Run migrations (when available)")


def run_tests():
    """Run basic tests."""
    print("Running tests...")
    
    try:
        subprocess.run(
            [sys.executable, "-m", "pytest", "tests/", "-v"],
            check=False,
        )
    except subprocess.CalledProcessError:
        print("⚠️  Some tests failed (this may be expected)")


def main():
    """Main setup flow."""
    print_section("Trading Agents - Setup")
    
    print("This script will help you set up the trading agents system.\n")
    
    # Check Python
    check_python_version()
    
    # Create directories
    print_section("Creating Directories")
    create_directories()
    
    # Create .env
    print_section("Configuration")
    create_env_file()
    
    # Install dependencies
    print_section("Installing Dependencies")
    install_dependencies()
    
    # Database setup
    print_section("Database")
    setup_database()
    
    # Tests
    print_section("Testing")
    run_tests()
    
    # Summary
    print_section("Setup Complete!")
    print("Next steps:")
    print("  1. Edit .env with your API keys")
    print("  2. Set up PostgreSQL database")
    print("  3. Start development: python main.py")
    print("  4. Start API server: uvicorn src.api.main:app --reload")
    print("\nDocumentation: see README.md and DEVELOPMENT.md")


if __name__ == "__main__":
    main()

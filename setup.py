"""
Initial setup script for Faculty-Company Alignment Engine
Run this after cloning the repository
"""
import os
import sys
from pathlib import Path


def main():
    """Run initial setup"""
    print("=" * 70)
    print("FACULTY-COMPANY ALIGNMENT ENGINE - SETUP")
    print("=" * 70)
    
    project_root = Path(__file__).parent
    
    # Check Python version
    print("\n1. Checking Python version...")
    if sys.version_info < (3, 10):
        print("   ❌ Python 3.10+ required")
        print(f"   Current version: {sys.version}")
        return 1
    print(f"   ✅ Python {sys.version_info.major}.{sys.version_info.minor}")
    
    # Create .env from example
    print("\n2. Setting up environment file...")
    env_file = project_root / ".env"
    env_example = project_root / ".env.example"
    
    if env_file.exists():
        print("   ⚠️  .env already exists - skipping")
    elif env_example.exists():
        import shutil
        shutil.copy(env_example, env_file)
        print("   ✅ Created .env from .env.example")
        print("   ⚠️  IMPORTANT: Edit .env with your credentials!")
    else:
        print("   ❌ .env.example not found")
        return 1
    
    # Create directories
    print("\n3. Creating directories...")
    dirs = ['data', 'cache', 'output']
    for dir_name in dirs:
        dir_path = project_root / dir_name
        dir_path.mkdir(exist_ok=True)
        print(f"   ✅ {dir_name}/")
    
    # Check for venv
    print("\n4. Checking virtual environment...")
    venv_path = project_root / "venv"
    if venv_path.exists():
        print("   ✅ Virtual environment exists")
    else:
        print("   ⚠️  No virtual environment found")
        print("   Run: python -m venv venv")
    
    # Install dependencies (if in venv)
    print("\n5. Checking dependencies...")
    if sys.prefix != sys.base_prefix:  # In virtual environment
        print("   ✅ Running in virtual environment")
        
        response = input("\n   Install dependencies now? (y/n): ").lower()
        if response == 'y':
            import subprocess
            try:
                subprocess.check_call([
                    sys.executable, 
                    "-m", 
                    "pip", 
                    "install", 
                    "-r", 
                    str(project_root / "requirements.txt")
                ])
                print("   ✅ Dependencies installed")
            except subprocess.CalledProcessError:
                print("   ❌ Failed to install dependencies")
                return 1
    else:
        print("   ⚠️  Not in virtual environment")
        print("   Activate with: .\\venv\\Scripts\\Activate.ps1")
    
    # Final instructions
    print("\n" + "=" * 70)
    print("NEXT STEPS")
    print("=" * 70)
    print("\n1. Edit .env file with your credentials:")
    print("   - BEDROCK_API_KEY")
    print("   - FABRIC_SERVER")
    print("   - FABRIC_DATABASE")
    print("\n2. Activate virtual environment (if not already):")
    print("   .\\venv\\Scripts\\Activate.ps1")
    print("\n3. Test configuration:")
    print("   python -c \"from config import config; config.validate()\"")
    print("\n4. Test Fabric connection:")
    print("   python scripts\\test_connection.py")
    print("\n5. Run POC test:")
    print("   python main.py --poc --companies 5 --faculty 3")
    print("\n" + "=" * 70)
    print("✅ Setup complete!")
    print("=" * 70)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

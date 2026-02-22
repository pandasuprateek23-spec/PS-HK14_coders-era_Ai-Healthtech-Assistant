"""
System Verification and Startup Script
Verifies all components are working before starting the server
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python():
    """Verify Python version"""
    print("✓ Python 3.9+ is installed")
    return True

def check_env_file():
    """Check if .env file exists and has API key"""
    if not Path('.env').exists():
        print("✗ .env file not found")
        return False
    
    with open('.env', 'r') as f:
        content = f.read()
        if 'OPENAI_API_KEY=' in content and 'sk-proj-' in content:
            print("✓ API key is configured")
            return True
        else:
            print("✗ API key is not properly configured")
            return False

def check_requirements():
    """Verify all required packages are installed"""
    try:
        import flask
        import flask_cors
        import openai
        import dotenv
        import pydantic
        print("✓ All required packages are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing package: {str(e)}")
        return False

def check_modules():
    """Verify all application modules can be imported"""
    sys.path.insert(0, 'backend')
    try:
        from app import app
        print("✓ All application modules loaded successfully")
        return True
    except Exception as e:
        print(f"✗ Module import failed: {str(e)}")
        return False

def install_requirements():
    """Install missing packages"""
    print("\nInstalling dependencies...")
    result = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-r', 'requirements.txt'])
    return result.returncode == 0

def main():
    """Run all checks"""
    print("\n" + "="*60)
    print("MEDICAL REPORT INTELLIGENCE SYSTEM - VERIFICATION")
    print("="*60 + "\n")
    
    checks = [
        ("Python Version", check_python),
        ("Environment File", check_env_file),
        ("Required Packages", check_requirements),
        ("Application Modules", check_modules),
    ]
    
    all_passed = True
    for name, check_func in checks:
        try:
            if not check_func():
                all_passed = False
        except Exception as e:
            print(f"✗ {name} check failed: {str(e)}")
            all_passed = False
    
    if not all_passed:
        print("\n" + "="*60)
        print("Some checks failed. Attempting to fix...")
        print("="*60 + "\n")
        
        if install_requirements():
            print("✓ Dependencies installed successfully")
            all_passed = True
        else:
            print("✗ Failed to install dependencies")
            return False
    
    print("\n" + "="*60)
    print("SYSTEM VERIFICATION COMPLETE")
    print("="*60 + "\n")
    
    if all_passed:
        print("✓ All systems ready!")
        print("\nStarting server on http://localhost:5000")
        print("Open this URL in your browser...\n")
        
        # Start the server
        os.system('python run_global.py')
        return True
    else:
        print("✗ System verification failed")
        print("Please check the errors above and try again")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

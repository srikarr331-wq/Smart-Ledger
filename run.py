#!/usr/bin/env python3
"""
Smart Digital Ledger - Cross-platform Quick Start Script
Starts both Backend (FastAPI) and Frontend (Streamlit) applications
"""

import os
import sys
import subprocess
import time
import platform

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*50)
    print(f"  {text}")
    print("="*50 + "\n")

def create_venv():
    """Create virtual environment if it doesn't exist"""
    venv_path = "venv"
    
    if not os.path.exists(venv_path):
        print_header("Creating Virtual Environment")
        subprocess.run([sys.executable, "-m", "venv", venv_path])
        print("✅ Virtual environment created")
    else:
        print("✅ Virtual environment already exists")

def install_dependencies():
    """Install dependencies"""
    print_header("Installing Dependencies")
    
    # Get pip executable
    if platform.system() == "Windows":
        pip = os.path.join("venv", "Scripts", "pip")
    else:
        pip = os.path.join("venv", "bin", "pip")
    
    # Check if already installed
    try:
        result = subprocess.run([pip, "list"], capture_output=True, text=True)
        if "fastapi" in result.stdout:
            print("✅ Dependencies already installed")
            return
    except:
        pass
    
    # Install requirements
    print("Installing packages from requirements.txt...")
    subprocess.run([pip, "install", "-r", "requirements.txt"])
    print("✅ Dependencies installed")

def get_python_executable():
    """Get correct Python executable for virtual environment"""
    if platform.system() == "Windows":
        return os.path.join("venv", "Scripts", "python.exe")
    else:
        return os.path.join("venv", "bin", "python")

def start_backend():
    """Start FastAPI backend"""
    print_header("Starting Backend API (FastAPI)")
    
    python_exe = get_python_executable()
    
    print("🚀 Backend starting on http://127.0.0.1:8000")
    print("📖 API Docs: http://127.0.0.1:8000/docs")
    print("\nPress Ctrl+C to stop backend")
    
    try:
        subprocess.run([python_exe, "-m", "uvicorn", "api.main:app", "--reload"])
    except KeyboardInterrupt:
        print("\n✅ Backend stopped")

def start_frontend():
    """Start Streamlit frontend"""
    print_header("Starting Frontend (Streamlit)")
    
    python_exe = get_python_executable()
    
    # Wait for backend to start
    print("⏳ Waiting for backend to initialize...")
    time.sleep(3)
    
    print("🎨 Frontend starting on http://localhost:8501")
    print("\nPress Ctrl+C to stop frontend")
    
    try:
        subprocess.run([python_exe, "-m", "streamlit", "run", "app.py"])
    except KeyboardInterrupt:
        print("\n✅ Frontend stopped")

def main():
    """Main function"""
    print("\n")
    print("╔" + "="*48 + "╗")
    print("║" + " "*48 + "║")
    print("║" + "  📚 SMART DIGITAL LEDGER - STARTUP".center(48) + "║")
    print("║" + " "*48 + "║")
    print("╚" + "="*48 + "╝")
    
    # Step 1: Create virtual environment
    create_venv()
    
    # Step 2: Install dependencies
    install_dependencies()
    
    # Step 3: Start services
    print_header("Setup Complete - Starting Services")
    
    print("✅ All systems ready!")
    print("\nChoose what to run:")
    print("1. Backend Only (FastAPI)")
    print("2. Frontend Only (Streamlit)")
    print("3. Both (Recommended)")
    print("4. Exit")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    if choice == "1":
        start_backend()
    elif choice == "2":
        start_frontend()
    elif choice == "3":
        print("\n⚠️  You will need to open this terminal in two separate windows")
        print("   Or use run.bat (Windows) for automatic dual-window start")
        print("\nFor now, starting backend first...")
        print("After backend is running, open another terminal and run: streamlit run app.py")
        start_backend()
    else:
        print("Exiting...")
        sys.exit(0)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✅ Application stopped. Thank you for using Smart Digital Ledger!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)

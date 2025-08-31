#!/usr/bin/env python3
"""
Setup script for SurveilAI - AI-Based Smart Surveillance & Emergency Response System
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def print_banner():
    """Print setup banner"""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║    SurveilAI - AI-Based Smart Surveillance System           ║
    ║                                                              ║
    ║    Setup and Installation Script                            ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python version: {sys.version}")

def check_dependencies():
    """Check if required system dependencies are installed"""
    print("\n🔍 Checking system dependencies...")
    
    # Check for OpenCV
    try:
        import cv2
        print("✅ OpenCV is available")
    except ImportError:
        print("❌ OpenCV not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "opencv-python"])
    
    # Check for other dependencies
    dependencies = [
        "numpy",
        "flask",
        "requests",
        "pillow"
    ]
    
    for dep in dependencies:
        try:
            __import__(dep)
            print(f"✅ {dep} is available")
        except ImportError:
            print(f"❌ {dep} not found. Installing...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])

def install_python_dependencies():
    """Install Python dependencies from requirements.txt"""
    print("\n📦 Installing Python dependencies...")
    
    if os.path.exists("requirements.txt"):
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✅ Python dependencies installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ Error installing Python dependencies: {e}")
            return False
    else:
        print("❌ requirements.txt not found")
        return False
    
    return True

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = [
        "logs",
        "data",
        "models",
        "uploads",
        "templates",
        "static"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def setup_environment():
    """Setup environment configuration"""
    print("\n⚙️  Setting up environment configuration...")
    
    if not os.path.exists(".env"):
        if os.path.exists("env.example"):
            shutil.copy("env.example", ".env")
            print("✅ Created .env file from template")
            print("⚠️  Please edit .env file with your configuration")
        else:
            print("❌ env.example not found")
            return False
    else:
        print("✅ .env file already exists")
    
    return True

def setup_database():
    """Setup database configuration"""
    print("\n🗄️  Database setup...")
    
    print("📋 Database options:")
    print("1. MongoDB (recommended)")
    print("2. SQLite (for development)")
    print("3. Skip database setup")
    
    choice = input("\nSelect database option (1-3): ").strip()
    
    if choice == "1":
        print("📋 MongoDB setup instructions:")
        print("1. Install MongoDB: https://docs.mongodb.com/manual/installation/")
        print("2. Start MongoDB service")
        print("3. Update MONGODB_URI in .env file")
        print("4. Create database: surveilai")
    elif choice == "2":
        print("✅ SQLite will be used (no additional setup required)")
    else:
        print("⏭️  Skipping database setup")

def setup_notifications():
    """Setup notification services"""
    print("\n📱 Notification services setup...")
    
    print("📋 Available notification services:")
    print("1. Twilio (SMS)")
    print("2. Email (SMTP)")
    print("3. Skip notification setup")
    
    choice = input("\nSelect notification service (1-3): ").strip()
    
    if choice == "1":
        print("📋 Twilio setup instructions:")
        print("1. Sign up at: https://www.twilio.com/")
        print("2. Get Account SID and Auth Token")
        print("3. Get a phone number")
        print("4. Update TWILIO_* variables in .env file")
    elif choice == "2":
        print("📋 Email setup instructions:")
        print("1. Configure SMTP settings in .env file")
        print("2. For Gmail, use app password")
        print("3. Test email configuration")
    else:
        print("⏭️  Skipping notification setup")

def run_tests():
    """Run basic tests"""
    print("\n🧪 Running basic tests...")
    
    try:
        # Test imports
        import flask
        import cv2
        import numpy as np
        print("✅ All imports successful")
        
        # Test AI detection
        from ai_detection import ThreatDetector
        detector = ThreatDetector()
        print("✅ AI detection module loaded")
        
        # Test notification system
        from notification_system import NotificationSystem
        notification = NotificationSystem()
        print("✅ Notification system loaded")
        
        print("✅ All tests passed")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def start_application():
    """Start the application"""
    print("\n🚀 Starting SurveilAI application...")
    
    try:
        subprocess.run([sys.executable, "app.py"])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error starting application: {e}")

def main():
    """Main setup function"""
    print_banner()
    
    print("🔧 SurveilAI Setup and Installation")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Check dependencies
    check_dependencies()
    
    # Install Python dependencies
    if not install_python_dependencies():
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Setup environment
    if not setup_environment():
        print("❌ Failed to setup environment")
        sys.exit(1)
    
    # Setup database
    setup_database()
    
    # Setup notifications
    setup_notifications()
    
    # Run tests
    if not run_tests():
        print("❌ Tests failed")
        sys.exit(1)
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Edit .env file with your configuration")
    print("2. Configure your cameras and detection models")
    print("3. Set up emergency contacts")
    print("4. Start the application: python app.py")
    print("5. Access dashboard at: http://localhost:5000")
    
    # Ask if user wants to start the application
    start_now = input("\n🚀 Start application now? (y/n): ").strip().lower()
    if start_now == 'y':
        start_application()

if __name__ == "__main__":
    main()



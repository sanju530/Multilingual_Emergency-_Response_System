#!/usr/bin/env python3
"""
Enhanced Emergency Response System Startup Script

This script initializes the database and starts the enhanced system with all new features:
- Database initialization
- System health check
- Enhanced WebSocket server startup
"""

import os
import sys
import subprocess
import time
import requests
from pathlib import Path

def print_banner():
    """Print system startup banner"""
    print("🚨" + "="*60 + "🚨")
    print("🚨           ENHANCED EMERGENCY RESPONSE SYSTEM           🚨")
    print("🚨" + "="*60 + "🚨")
    print()
    print("✨ Features:")
    print("   ✅ Real Whisper audio processing")
    print("   ✅ Priority & urgency analysis")
    print("   ✅ Intelligent dispatch routing")
    print("   ✅ Database storage & logging")
    print("   ✅ Notification integration")
    # Removed geolocation capture
    print()

def check_dependencies():
    """Check if required dependencies are available"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        "fastapi", "uvicorn", "sqlalchemy", "transformers", 
        "torch", "whisper", "requests"
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"   ❌ {package} - MISSING")
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("   Please install missing packages:")
        print("   pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies available")
    return True

def initialize_database():
    """Initialize the database and create tables"""
    print("\n🗄️  Initializing database...")
    
    try:
        from models import create_database
        create_database()
        print("✅ Database initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False

def check_system_health():
    """Check if the system is running and healthy"""
    print("\n🏥 Checking system health...")
    
    try:
        response = requests.get("http://localhost:8080/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ Server Status: {health_data.get('status', 'Unknown')}")
            print(f"   Service: {health_data.get('service', 'Unknown')}")
            print(f"   Emergency Functions: {health_data.get('emergency_functions', False)}")
            print(f"   New Modules: {health_data.get('new_modules', False)}")
            print(f"   Database: {health_data.get('database', 'Unknown')}")
            return True
        else:
            print(f"❌ Health check failed: HTTP {response.status_code}")
            return False
    except requests.exceptions.RequestException:
        print("❌ Server not responding")
        return False

def start_server():
    """Start the enhanced WebSocket server"""
    print("\n🚀 Starting Enhanced Emergency Response System...")
    print("   Server will be available at:")
    print("   - WebSocket: ws://localhost:8080/ws/audio")
    print("   - HTTP API: http://localhost:8080")
    print("   - API Docs: http://localhost:8080/docs")
    print()
    print("   Press Ctrl+C to stop the server")
    print()
    
    try:
        # Start the server using uvicorn
        cmd = [
            sys.executable, "-m", "uvicorn", 
            "ws_server:app", 
            "--host", "0.0.0.0", 
            "--port", "8080", 
            "--reload"
        ]
        
        print("🔄 Starting server...")
        process = subprocess.Popen(cmd, cwd=os.getcwd())
        
        # Wait a moment for server to start
        time.sleep(3)
        
        # Check if server started successfully
        if check_system_health():
            print("\n🎉 Enhanced Emergency Response System is running!")
            print("   You can now:")
            print("   - Test the system: python test_enhanced_client.py")
            print("   - View API docs: http://localhost:8080/docs")
            print("   - Monitor incidents: http://localhost:8080/incidents")
            print()
            
            try:
                # Keep the server running
                process.wait()
            except KeyboardInterrupt:
                print("\n🛑 Shutting down server...")
                process.terminate()
                process.wait()
                print("✅ Server stopped")
        else:
            print("❌ Server failed to start properly")
            process.terminate()
            return False
            
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        return False
    
    return True

def main():
    """Main startup function"""
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Cannot start system - missing dependencies")
        sys.exit(1)
    
    # Initialize database
    if not initialize_database():
        print("\n❌ Cannot start system - database initialization failed")
        sys.exit(1)
    
    # Start server
    if not start_server():
        print("\n❌ Failed to start Enhanced Emergency Response System")
        sys.exit(1)

if __name__ == "__main__":
    main()

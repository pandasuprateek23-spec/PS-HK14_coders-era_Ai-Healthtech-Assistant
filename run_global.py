"""
Global Live Server - Exposes Medical Report Intelligence System to the internet
Makes system accessible on all network interfaces
"""

import os
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

# Start Flask app with global exposure
if __name__ == "__main__":
    from app import app
    
    print("\n" + "="*60)
    print("MEDICAL REPORT INTELLIGENCE SYSTEM - GLOBAL LIVE MODE")
    print("="*60)
    
    # Get local IP
    import socket
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    
    print(f"\n✅ SYSTEM IS LIVE ON:")
    print(f"   Local:    http://localhost:5000")
    print(f"   Network:  http://{local_ip}:5000")
    print(f"   Hostname: http://{hostname}:5000")
    
    print("\n📋 Share any of these URLs with anyone on your network!")
    print("🌍 For global access, use your public IP address or domain")
    print("="*60 + "\n")
    
    # Start Flask app on all interfaces
    app.run(host='0.0.0.0', port=5000, debug=False)

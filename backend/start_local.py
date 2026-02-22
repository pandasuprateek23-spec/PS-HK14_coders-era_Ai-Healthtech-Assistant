"""
Start the Flask app bound to localhost for local development.

This script prefers 127.0.0.1 to avoid network/firewall issues when testing
from the same machine. It will try port 5000, then 8080 if 5000 is busy.

Run from repo root:
    python backend/start_local.py
"""
import os
import socket
import sys
from time import sleep


def port_is_free(port, host='127.0.0.1'):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind((host, port))
            return True
        except OSError:
            return False


def find_free_port(preferred=(5000, 8080), host='127.0.0.1'):
    for p in preferred:
        if port_is_free(p, host=host):
            return p
    # fallback: ask OS for an ephemeral port
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((host, 0))
        return s.getsockname()[1]


def main():
    # Ensure backend is importable
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__)) ))

    try:
        from app import app
    except Exception as e:
        print('Failed to import `app` from backend:', e)
        sys.exit(1)

    host = os.getenv('BIND_HOST', '127.0.0.1')
    preferred_ports = (int(os.getenv('PORT')),) if os.getenv('PORT') else (5000, 8080)
    port = find_free_port(preferred_ports, host=host)

    print('\nStarting local Flask server for development')
    print(f'  Host: http://{host}:{port}')
    print('  Press Ctrl+C to stop')

    # Small sleep so printed hints appear before server logs
    sleep(0.2)

    # Turn on debug if FLASK_ENV is development
    debug = os.getenv('FLASK_ENV', 'development') == 'development'

    app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    main()

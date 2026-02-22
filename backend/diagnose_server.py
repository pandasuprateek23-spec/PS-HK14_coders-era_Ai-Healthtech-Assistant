"""
Server diagnostic helper

Run this from the repository root to check whether the backend is listening
on port 5000, test the `/health` endpoint, and provide simple firewall
and networking guidance.

Usage (PowerShell):
    python backend/diagnose_server.py

This script does NOT change firewall or process state; it helps pinpoint
why a browser reports "ERR_CONNECTION_REFUSED".
"""
import socket
import subprocess
import sys
import platform
import urllib.request


PORT = 5000
HOSTS = ["127.0.0.1", "localhost"]


def check_connect(host, port, timeout=2.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        s.close()
        return True
    except Exception:
        return False


def try_http_get(url, timeout=3.0):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read(1024).decode(errors='replace')
    except Exception as e:
        return None, str(e)


def netstat_search(port):
    try:
        if platform.system().lower().startswith('windows'):
            proc = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
            out = proc.stdout
        else:
            proc = subprocess.run(['ss', '-ltnp'], capture_output=True, text=True)
            out = proc.stdout
        lines = [l for l in out.splitlines() if f":{port} " in l or f":{port}\n" in l or f":{port}\r" in l]
        return lines
    except Exception as e:
        return [f"netstat/ss not available: {e}"]


def main():
    print('\n== Server diagnostic helper ==')
    print(f'Checking port {PORT} listeners...')

    netstat_lines = netstat_search(PORT)
    if netstat_lines:
        print('\nnetstat/ss found these lines referencing the port:')
        for l in netstat_lines:
            print('  ', l)
    else:
        print('\nNo active listeners found for port', PORT)

    for h in HOSTS:
        ok = check_connect(h, PORT)
        print(f'Connect to {h}:{PORT}:', 'OK' if ok else 'FAILED')

    print('\nAttempting HTTP GET to /health on 127.0.0.1')
    status, body = try_http_get(f'http://127.0.0.1:{PORT}/health')
    if status:
        print(f'HTTP GET succeeded: status={status}')
        print('Response snippet:\n', body[:1000])
        print('\nIf this succeeded, open http://127.0.0.1:5000/ in your browser.')
        return 0
    else:
        print('HTTP GET failed:', body)

    print('\nQuick troubleshooting steps:')
    print('- Ensure the server process is running. From the repo root run:')
    print('    python run_global.py')
    print("  or (inside backend)\n    python app.py")

    print('\n- If the server is running but connection fails:')
    print('  * Try using 127.0.0.1 instead of localhost in the browser.')
    print('  * Check for proxies: System Settings -> Network -> Proxy -> Turn off')
    print('  * Temporarily disable Windows Firewall / AV to test connectivity')

    if platform.system().lower().startswith('windows'):
        print('\n- To check for a firewall rule allowing port 5000 (requires admin):')
        print('    netsh advfirewall firewall show rule name=all | findstr /I "5000"')
        print('\n- To add a rule allowing TCP port 5000 (admin required):')
        print('    netsh advfirewall firewall add rule name="Allow5000" dir=in action=allow protocol=TCP localport=5000')

    print('\n- If another process is using port 5000, kill it or choose another port:')
    print('    netstat -ano | findstr :5000')
    print('    taskkill /PID <PID> /F')

    print('\nIf you paste the output of this script here, I will diagnose the next steps.')
    return 1


if __name__ == '__main__':
    sys.exit(main())

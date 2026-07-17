"""
run.py — One-click launcher for AI Career Guidance App
Run: python run.py  OR  double-click START.bat
"""
import subprocess, sys, time, webbrowser, urllib.request, os

PORT = 5001
URL  = f"http://localhost:{PORT}"

def wait_for_server(timeout=30):
    print(f"Waiting for server at {URL} ...")
    for _ in range(timeout):
        try:
            urllib.request.urlopen(f"{URL}/api/health", timeout=1)
            return True
        except Exception:
            time.sleep(1)
    return False

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print("=" * 52)
    print("  AI Career Guidance — IBM watsonx.ai Granite")
    print("=" * 52)
    print(f"\n  Starting server on {URL}\n  Press Ctrl+C in the server window to stop.\n")
    server = subprocess.Popen([sys.executable, "app.py"])
    if wait_for_server():
        print(f"\n  ✅ Server ready! Opening {URL}\n")
        webbrowser.open(URL)
    else:
        print(f"\n  Server starting slowly — open manually: {URL}")
    try:
        server.wait()
    except KeyboardInterrupt:
        print("\n  Shutting down...")
        server.terminate()

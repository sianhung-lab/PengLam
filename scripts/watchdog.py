import os
import time
import subprocess
import signal
import threading
import json
from http.server import HTTPServer, BaseHTTPRequestHandler

# Configuration
SECRET_TOKEN = "0a1b2c3d4e5f6g7h8i9j" # Must match heartbeat.py
PORT = int(os.environ.get("PORT", 18790)) # Railway provides PORT environment variable
FAILOVER_THRESHOLD = 180 # Seconds without heartbeat before taking over
CHECK_INTERVAL = 30 # Seconds
START_COMMAND = "node index.js" # Command to start OpenClaw on server

class WatchdogServer:
    def __init__(self):
        self.last_heartbeat = time.time()
        self.process = None
        self.lock = threading.Lock()
        self.running = True

    def update_heartbeat(self):
        with self.lock:
            self.last_heartbeat = time.time()
            if self.process:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Heartbeat received. Stopping Server Instance...")
                self.stop_openclaw()

    def start_openclaw(self):
        if self.process is None:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Starting Server OpenClaw...")
            self.process = subprocess.Popen(START_COMMAND, shell=True, preexec_fn=os.setsid)

    def stop_openclaw(self):
        if self.process:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Stopping Server OpenClaw...")
            try:
                os.killpg(os.getpgid(self.process.pid), signal.SIGTERM)
            except Exception as e:
                print(f"Error stopping process: {e}")
            self.process = None

    def monitor(self):
        while self.running:
            with self.lock:
                elapsed = time.time() - self.last_heartbeat
                if elapsed > FAILOVER_THRESHOLD:
                    if self.process is None:
                        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] WARNING: Local PC silent for {elapsed:.0f}s. Failing over...")
                        self.start_openclaw()
                else:
                    if self.process:
                        self.stop_openclaw()
            time.sleep(CHECK_INTERVAL)

watchdog = WatchdogServer()

class HeartbeatHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/heartbeat':
            token = self.headers.get('X-OpenClaw-Token')
            if token == SECRET_TOKEN:
                watchdog.update_heartbeat()
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"OK")
            else:
                self.send_response(403)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

def run_server():
    server = HTTPServer(('0.0.0.0', PORT), HeartbeatHandler)
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Watchdog listening on port {PORT}...")
    server.serve_forever()

if __name__ == "__main__":
    monitor_thread = threading.Thread(target=watchdog.monitor, daemon=True)
    monitor_thread.start()
    try:
        run_server()
    except KeyboardInterrupt:
        watchdog.running = False
        watchdog.stop_openclaw()
        print("Watchdog stopped.")

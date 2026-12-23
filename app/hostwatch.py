"""Hostwatch: a tiny web service that reports on the machine it runs on.

Standard library only, so there is nothing to pip install.
"""
import json
import os
import shutil
import signal
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def parse_meminfo(text):
    """Return percent of memory in use, given the text of /proc/meminfo."""
    values = {}
    for line in text.splitlines():
        name, _, rest = line.partition(":")
        values[name] = int(rest.split()[0])
    used = values["MemTotal"] - values["MemAvailable"]
    return round(100 * used / values["MemTotal"], 1)


def is_healthy(disk_percent, limit):
    return disk_percent < limit


def collect():
    disk = shutil.disk_usage("/")
    with open("/proc/meminfo") as f:
        memory = parse_meminfo(f.read())
    with open("/proc/loadavg") as f:
        load = float(f.read().split()[0])
    return {
        "version": os.environ.get("APP_VERSION", "dev"),
        "load_1m": load,
        "memory_percent": memory,
        "disk_percent": round(100 * disk.used / disk.total, 1),
	"hostname": os.uname().nodename,
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        stats = collect()
        if self.path == "/":
            self.reply(200, stats)
        elif self.path == "/healthz":
            limit = float(os.environ.get("DISK_LIMIT", "90"))
            ok = is_healthy(stats["disk_percent"], limit)
            self.reply(200 if ok else 503, {"status": "ok" if ok else "disk over limit"})
        else:
            self.reply(404, {"error": "not found"})

    def reply(self, code, body):
        data = (json.dumps(body) + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    # systemd and Docker both stop a program by sending SIGTERM.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    port = int(os.environ.get("PORT", "8080"))
    print(f"hostwatch listening on port {port}", flush=True)
    ThreadingHTTPServer(("", port), Handler).serve_forever()


if __name__ == "__main__":
    main()

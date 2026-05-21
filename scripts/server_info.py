import json
import socket
import subprocess
import urllib.request
import urllib.error



WEBHOOK_URL = "__WEBHOOK_URL__"
MONITORED_PORT = __MONITORED_PORT__


def get_hostname():
    return socket.gethostname()


def get_cpu_usage():
    result = subprocess.run(
        ["top", "-bn1"],
        capture_output=True,
        text=True
    )
    for line in result.stdout.splitlines():
        if "Cpu(s)" in line or "%Cpu" in line:
            idle = float(line.split()[7].replace(",", "."))
            return round(100.0 - idle, 1)
    return None


def get_memory_usage():
    result = subprocess.run(
        ["free", "-m"],
        capture_output=True,
        text=True
    )
    lines = result.stdout.splitlines()
    parts = lines[1].split()
    total = int(parts[1])
    used = int(parts[2])
    percent = round((used / total) * 100, 1)
    return {"total_mb": total, "used_mb": used, "percent": percent}


def get_disk_usage():
    result = subprocess.run(
        ["df", "-h", "/"],
        capture_output=True,
        text=True
    )
    lines = result.stdout.splitlines()
    parts = lines[1].split()
    return {"total": parts[1], "used": parts[2], "percent": parts[4]}


def check_port(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(2)
        result = s.connect_ex(("localhost", port))
        return result == 0
    
def collect_info():
    return {
        "hostname": get_hostname(),
        "cpu_percent": get_cpu_usage(),
        "memory": get_memory_usage(),
        "disk": get_disk_usage(),
        "port_check": {
            "port": MONITORED_PORT,
            "is_running": check_port(MONITORED_PORT)
        }
    }


def send_to_webhook(payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        WEBHOOK_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            print(f"Sent successfully. Status: {response.status}")
    except urllib.error.URLError as e:
        print(f"Failed to send: {e.reason}")


if __name__ == "__main__":
    info = collect_info()
    print(json.dumps(info, indent=2))
    send_to_webhook(info)
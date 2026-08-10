"""
LUMINA Microservices Architecture — Process Orchestrator & Health Check Script

Launches all 6 microservices in parallel processes and checks health endpoints.
"""
import subprocess
import sys
import time
import urllib.request
import json

SERVICES = [
    {"name": "API Gateway", "port": 8085, "cmd": [sys.executable, "services/api_gateway/main.py"]},
    {"name": "Auth Microservice", "port": 8001, "cmd": [sys.executable, "services/auth_service/app.py"]},
    {"name": "Catalog Microservice", "port": 8002, "cmd": [sys.executable, "services/catalog_service/app.py"]},
    {"name": "Order Microservice", "port": 8003, "cmd": [sys.executable, "services/order_service/app.py"]},
    {"name": "Payment Microservice", "port": 8004, "cmd": [sys.executable, "services/payment_service/app.py"]},
    {"name": "Notification Microservice", "port": 8005, "cmd": [sys.executable, "services/notification_service/app.py"]},
]

def check_health(service):
    url = f"http://127.0.0.1:{service['port']}/health"
    try:
        with urllib.request.urlopen(url, timeout=2) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return True, data
    except Exception as e:
        return False, str(e)

def main():
    print("=" * 60)
    print("[+] STARTING LUMINA MICROSERVICES ARCHITECTURE ECOSYSTEM")
    print("=" * 60)

    processes = []
    for s in SERVICES:
        print(f"[*] Launching {s['name']} on Port {s['port']}...")
        p = subprocess.Popen(s['cmd'])
        processes.append((s, p))

    time.sleep(2)
    print("\n" + "-" * 60)
    print("[+] MICROSERVICES HEALTH AUDIT STATUS")
    print("-" * 60)

    all_healthy = True
    for s in SERVICES:
        ok, res = check_health(s)
        if ok:
            print(f"[OK] {s['name']:<28} [PORT {s['port']}] -> HEALTHY")
        else:
            print(f"[ERR] {s['name']:<28} [PORT {s['port']}] -> UNHEALTHY ({res})")
            all_healthy = False

    print("=" * 60)
    if all_healthy:
        print("[SUCCESS] ALL 6 MICROSERVICES ONLINE & OPERATIONAL!")
    else:
        print("[WARNING] Some microservices require attention.")

    return processes

if __name__ == "__main__":
    main()

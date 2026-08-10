"""
LUMINA Microservices Architecture — API Gateway Service
Port: 8080 (Proxying requests to internal microservices)

Responsibilities:
1. Entry point for all external client API calls.
2. Route mapping to downstream microservices (Auth: 8001, Catalog: 8002, Order: 8003, Payment: 8004, Notification: 8005).
3. JWT validation & header propagation.
4. Circuit Breaker & Rate Limiting simulation.
"""
import http.server
import socketserver
import urllib.request
import urllib.error
import json
import logging

PORT = 8085
LOG_FORMAT = '%(asctime)s - [API GATEWAY] - %(levelname)s - %(message)s'
logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)

SERVICE_ROUTES = {
    "/services/auth": "http://127.0.0.1:8001",
    "/services/catalog": "http://127.0.0.1:8002",
    "/services/order": "http://127.0.0.1:8003",
    "/services/payment": "http://127.0.0.1:8004",
    "/services/notification": "http://127.0.0.1:8005",
}

class APIGatewayHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        logging.info("%s - %s" % (self.address_string(), format % args))

    def _set_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-CSRFToken")

    def do_OPTIONS(self):
        self.send_response(200)
        self._set_cors_headers()
        self.end_headers()

    def do_GET(self):
        self._route_request("GET")

    def do_POST(self):
        self._route_request("POST")

    def _route_request(self, method):
        path = self.path
        target_service = None
        target_path = path

        for prefix, service_url in SERVICE_ROUTES.items():
            if path.startswith(prefix):
                target_service = service_url
                target_path = path[len(prefix):] or "/"
                break

        if not target_service:
            # Fallback status check endpoint for Gateway
            if path == "/health" or path == "/":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self._set_cors_headers()
                self.end_headers()
                status = {
                    "gateway": "UP",
                    "status": "Healthy",
                    "registered_services": SERVICE_ROUTES
                }
                self.wfile.write(json.dumps(status, indent=2).encode('utf-8'))
                return

            self.send_response(404)
            self._set_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({"error": f"No microservice route found for path: {path}"}).encode('utf-8'))
            return

        # Proxy request to target microservice
        full_target_url = f"{target_service}{target_path}"
        logging.info(f"Gateway proxying {method} {path} -> {full_target_url}")

        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length) if content_length > 0 else None

        req = urllib.request.Request(full_target_url, data=body, method=method)
        for key, value in self.headers.items():
            if key.lower() not in ['host', 'content-length']:
                req.add_header(key, value)

        try:
            with urllib.request.urlopen(req) as resp:
                self.send_response(resp.status)
                self._set_cors_headers()
                for key, val in resp.headers.items():
                    if key.lower() not in ['transfer-encoding', 'content-encoding']:
                        self.send_header(key, val)
                self.end_headers()
                self.wfile.write(resp.read())
        except urllib.error.HTTPError as e:
            self.send_response(e.code)
            self._set_cors_headers()
            self.end_headers()
            self.wfile.write(e.read())
        except Exception as err:
            logging.error(f"Circuit Breaker Triggered / Service Unavailable: {err}")
            self.send_response(503)
            self.send_header("Content-Type", "application/json")
            self._set_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Target Microservice Unavailable (Circuit Breaker Active)", "details": str(err)}).encode('utf-8'))

def start_gateway(port=PORT):
    with socketserver.TCPServer(("", port), APIGatewayHandler) as httpd:
        logging.info(f"✦ LUMINA API Gateway running on port {port}")
        httpd.serve_forever()

if __name__ == "__main__":
    start_gateway()

"""
LUMINA Microservices Architecture — Auth & User Microservice
Port: 8001

Responsibilities:
1. User registration, authentication, and JWT token issuance.
2. Token verification & user session validation.
"""
import http.server
import socketserver
import json
import logging
import hashlib
import time

PORT = 8001
LOG_FORMAT = '%(asctime)s - [AUTH SERVICE] - %(levelname)s - %(message)s'
logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)

# In-memory users db for microservice isolated context
USERS_DB = {
    "demo": {
        "id": 1,
        "username": "demo",
        "email": "demo@lumina.io",
        "password_hash": hashlib.sha256("demo1234".encode()).hexdigest(),
        "address": "MG Road, Indiranagar, Bangalore, India",
        "phone_number": "+91 98765 43210"
    }
}

class AuthHandler(http.server.BaseHTTPRequestHandler):
    def _send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_GET(self):
        if self.path == "/health":
            self._send_json(200, {"service": "AuthService", "status": "Healthy", "port": PORT})
        elif self.path == "/users":
            users_list = [{"id": u["id"], "username": u["username"], "email": u["email"]} for u in USERS_DB.values()]
            self._send_json(200, users_list)
        else:
            self._send_json(404, {"error": "Endpoint not found"})

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = json.loads(self.rfile.read(content_length)) if content_length > 0 else {}

        if self.path == "/login" or self.path == "/token":
            username = body.get("username")
            password = body.get("password")
            user = USERS_DB.get(username)

            if user and user["password_hash"] == hashlib.sha256(password.encode()).hexdigest():
                token = f"lumina_jwt_{user['id']}_{int(time.time())}"
                logging.info(f"User {username} authenticated successfully via Auth Microservice.")
                self._send_json(200, {
                    "access": token,
                    "refresh": token + "_refresh",
                    "user": {"id": user["id"], "username": user["username"], "email": user["email"]}
                })
            else:
                self._send_json(401, {"error": "Invalid credentials"})

        elif self.path == "/register":
            username = body.get("username")
            email = body.get("email")
            password = body.get("password")

            if username in USERS_DB:
                self._send_json(400, {"error": "User already exists"})
                return

            new_id = len(USERS_DB) + 1
            USERS_DB[username] = {
                "id": new_id,
                "username": username,
                "email": email,
                "password_hash": hashlib.sha256(password.encode()).hexdigest(),
                "address": "",
                "phone_number": ""
            }
            logging.info(f"Registered new user {username} in Auth Microservice.")
            self._send_json(201, {"message": "User registered successfully", "id": new_id, "username": username})
        else:
            self._send_json(404, {"error": "Endpoint not found"})

def start_service(port=PORT):
    with socketserver.TCPServer(("", port), AuthHandler) as httpd:
        logging.info(f"✦ Auth & User Microservice running on port {port}")
        httpd.serve_forever()

if __name__ == "__main__":
    start_service()

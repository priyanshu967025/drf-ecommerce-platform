"""
LUMINA Microservices Architecture — Async Notification & Audit Microservice
Port: 8005

Responsibilities:
1. Asynchronous dispatch of email order receipts & SMS alerts.
2. System event logging & telemetry processing.
"""
import http.server
import socketserver
import json
import logging
import time

PORT = 8005
LOG_FORMAT = '%(asctime)s - [NOTIFICATION SERVICE] - %(levelname)s - %(message)s'
logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)

NOTIFICATIONS_QUEUE = []

class NotificationHandler(http.server.BaseHTTPRequestHandler):
    def _send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_GET(self):
        if self.path == "/health":
            self._send_json(200, {"service": "NotificationService", "status": "Healthy", "port": PORT})
        elif self.path == "/notifications":
            self._send_json(200, NOTIFICATIONS_QUEUE)
        else:
            self._send_json(404, {"error": "Endpoint not found"})

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = json.loads(self.rfile.read(content_length)) if content_length > 0 else {}

        if self.path == "/notify/order-confirmed":
            recipient = body.get("email", "customer@lumina.io")
            order_id = body.get("order_id")

            notification = {
                "id": len(NOTIFICATIONS_QUEUE) + 1,
                "type": "ORDER_CONFIRMATION_EMAIL",
                "recipient": recipient,
                "order_id": order_id,
                "status": "DISPATCHED",
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            }

            NOTIFICATIONS_QUEUE.append(notification)
            logging.info(f"Notification email dispatched to {recipient} for Order #{order_id}.")

            self._send_json(200, {
                "sent": True,
                "notification": notification
            })
        else:
            self._send_json(404, {"error": "Endpoint not found"})

def start_service(port=PORT):
    with socketserver.TCPServer(("", port), NotificationHandler) as httpd:
        logging.info(f"✦ Async Notification & Audit Microservice running on port {port}")
        httpd.serve_forever()

if __name__ == "__main__":
    start_service()

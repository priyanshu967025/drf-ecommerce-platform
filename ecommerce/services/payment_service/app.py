"""
LUMINA Microservices Architecture — Payment Gateway Microservice
Port: 8004

Responsibilities:
1. Payment authorization & tokenization for UPI, Cards, NetBanking, COD.
2. Interacting with simulated Payment Gateway APIs & dispatching status webhooks.
"""
import http.server
import socketserver
import json
import logging
import time
import random

PORT = 8004
LOG_FORMAT = '%(asctime)s - [PAYMENT SERVICE] - %(levelname)s - %(message)s'
logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)

TRANSACTIONS_LOG = []

class PaymentHandler(http.server.BaseHTTPRequestHandler):
    def _send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_GET(self):
        if self.path == "/health":
            self._send_json(200, {"service": "PaymentService", "status": "Healthy", "port": PORT})
        elif self.path == "/transactions":
            self._send_json(200, TRANSACTIONS_LOG)
        else:
            self._send_json(404, {"error": "Endpoint not found"})

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = json.loads(self.rfile.read(content_length)) if content_length > 0 else {}

        if self.path == "/payments/process":
            order_id = body.get("order_id")
            amount = body.get("amount")
            method = body.get("payment_method", "UPI")

            txn_id = f"TXN{random.randint(10000000, 99999999)}"
            txn_record = {
                "txn_id": txn_id,
                "order_id": order_id,
                "amount": amount,
                "payment_method": method,
                "status": "SUCCESS",
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            }

            TRANSACTIONS_LOG.append(txn_record)
            logging.info(f"Payment {txn_id} authorized for Order #{order_id} via {method}.")

            self._send_json(200, {
                "success": True,
                "txn_id": txn_id,
                "status": "APPROVED",
                "receipt": txn_record
            })
        else:
            self._send_json(404, {"error": "Endpoint not found"})

def start_service(port=PORT):
    with socketserver.TCPServer(("", port), PaymentHandler) as httpd:
        logging.info(f"✦ Payment Gateway Microservice running on port {port}")
        httpd.serve_forever()

if __name__ == "__main__":
    start_service()

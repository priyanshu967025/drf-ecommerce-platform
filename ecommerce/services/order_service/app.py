"""
LUMINA Microservices Architecture — Order & Checkout Microservice
Port: 8003

Responsibilities:
1. Shopping cart processing & order creation.
2. Price calculation, GST tax computation, and invoice token generation.
"""
import http.server
import socketserver
import json
import logging
import time

PORT = 8003
LOG_FORMAT = '%(asctime)s - [ORDER SERVICE] - %(levelname)s - %(message)s'
logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)

ORDERS_DB = []

class OrderHandler(http.server.BaseHTTPRequestHandler):
    def _send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_GET(self):
        if self.path == "/health":
            self._send_json(200, {"service": "OrderService", "status": "Healthy", "port": PORT})
        elif self.path == "/orders":
            self._send_json(200, ORDERS_DB)
        else:
            self._send_json(404, {"error": "Endpoint not found"})

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = json.loads(self.rfile.read(content_length)) if content_length > 0 else {}

        if self.path == "/orders/checkout" or self.path == "/orders":
            items = body.get("items", [])
            user_id = body.get("user_id", 1)
            total_price = body.get("total_price", 0.0)

            order_id = len(ORDERS_DB) + 1001
            order_data = {
                "id": order_id,
                "order_number": f"LUM-{int(time.time())}",
                "user_id": user_id,
                "items": items,
                "total_price": total_price,
                "gst_amount": round(total_price * 0.18, 2),
                "status": "PROCESSING",
                "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            }

            ORDERS_DB.append(order_data)
            logging.info(f"Order #{order_id} created successfully in Order Microservice.")

            self._send_json(201, {
                "message": "Order created successfully",
                "order": order_data
            })
        else:
            self._send_json(404, {"error": "Endpoint not found"})

def start_service(port=PORT):
    with socketserver.TCPServer(("", port), OrderHandler) as httpd:
        logging.info(f"✦ Order & Checkout Microservice running on port {port}")
        httpd.serve_forever()

if __name__ == "__main__":
    start_service()

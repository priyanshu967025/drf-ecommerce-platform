"""
LUMINA Microservices Architecture — Product Catalog & Inventory Microservice
Port: 8002

Responsibilities:
1. Product catalog retrieval, category filtering, search.
2. Real-time inventory & stock availability management.
"""
import http.server
import socketserver
import json
import logging

PORT = 8002
LOG_FORMAT = '%(asctime)s - [CATALOG SERVICE] - %(levelname)s - %(message)s'
logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)

PRODUCTS_CATALOG = [
    {
        "id": 1,
        "name": "Sequoia Inspiring Musico ANC Headset",
        "category": "electronics",
        "price": 24999.00,
        "stock": 45,
        "description": "High-fidelity spatial audio wireless headphones with adaptive Active Noise Cancellation.",
        "image": "/static/images/hero_headphones.png"
    },
    {
        "id": 2,
        "name": "X-Bud Pro Wireless Earbuds",
        "category": "electronics",
        "price": 12499.00,
        "stock": 80,
        "description": "Ergonomic true-wireless earbuds with deep bass drivers and dual environmental noise cancelling mics.",
        "image": "/static/images/xbud_earbuds.png"
    },
    {
        "id": 3,
        "name": "Surface Light Grey Acoustic Headphone",
        "category": "electronics",
        "price": 18999.00,
        "stock": 30,
        "description": "Resting with bass ultra-comfortable over-ear headset with 45-hour battery life.",
        "image": "/static/images/spatial_headset.png"
    },
    {
        "id": 4,
        "name": "Obsidian Cyberpunk Soundbar",
        "category": "home",
        "price": 34999.00,
        "stock": 15,
        "description": "360-degree spatial soundbar with Dolby Atmos and RGB glassmorphic lighting strip.",
        "image": "/static/images/hero_headphones.png"
    }
]

class CatalogHandler(http.server.BaseHTTPRequestHandler):
    def _send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_GET(self):
        if self.path == "/health":
            self._send_json(200, {"service": "CatalogService", "status": "Healthy", "port": PORT})
        elif self.path == "/products" or self.path.startswith("/products?"):
            self._send_json(200, PRODUCTS_CATALOG)
        elif self.path.startswith("/products/"):
            try:
                prod_id = int(self.path.split("/")[-1])
                product = next((p for p in PRODUCTS_CATALOG if p["id"] == prod_id), None)
                if product:
                    self._send_json(200, product)
                else:
                    self._send_json(404, {"error": "Product not found"})
            except ValueError:
                self._send_json(400, {"error": "Invalid Product ID"})
        else:
            self._send_json(404, {"error": "Endpoint not found"})

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = json.loads(self.rfile.read(content_length)) if content_length > 0 else {}

        if self.path == "/inventory/check":
            product_id = body.get("product_id")
            requested_qty = body.get("quantity", 1)
            product = next((p for p in PRODUCTS_CATALOG if p["id"] == product_id), None)

            if product:
                available = product["stock"] >= requested_qty
                self._send_json(200, {
                    "product_id": product_id,
                    "available": available,
                    "current_stock": product["stock"]
                })
            else:
                self._send_json(404, {"error": "Product not found"})
        else:
            self._send_json(404, {"error": "Endpoint not found"})

def start_service(port=PORT):
    with socketserver.TCPServer(("", port), CatalogHandler) as httpd:
        logging.info(f"✦ Product Catalog & Inventory Microservice running on port {port}")
        httpd.serve_forever()

if __name__ == "__main__":
    start_service()

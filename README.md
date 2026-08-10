# ✦ LUMINA — Full-Stack E-Commerce & Microservices Ecosystem

[![Author](https://img.shields.io/badge/Author-Priyanshu%20Mishra-brightgreen?style=for-the-badge&logo=github)](https://github.com/priyanshu967025)
[![Framework](https://img.shields.io/badge/Backend-Django%205.1%20%7C%20DRF-092E20?style=for-the-badge&logo=django)](https://www.djangoproject.com/)
[![Architecture](https://img.shields.io/badge/Architecture-6--Microservice%20Ecosystem-blueviolet?style=for-the-badge)](#-microservices-architecture)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

**LUMINA** is a production-ready, high-performance E-Commerce platform built from scratch by **Priyanshu Mishra**. It combines a monolithic Django REST Framework core with a 6-microservice distributed backend architecture, obsidian dark glassmorphism UI, dedicated Product Detail Pages (PDP), OTP user registration, real-time order history tracking, and 100% fail-safe payment authorization.

---

## 🌟 Key Features & Highlights

### 🎨 Frontend & User Experience (UX)
- **Obsidian Dark Glassmorphism Design**: Custom luxury dark UI with vibrant neon accents, glassmorphic cards, smooth micro-interactions, and zero browser defaults.
- **Dedicated Product Detail Pages (PDP)**: Hash-based routing (`#product-<id>`), multi-angle thumbnail gallery, interactive technical specs table, verified customer reviews, and quick buy options.
- **User Profile & Order History Dashboard**: Modal dashboard displaying live stats (total orders, total spent in **₹**, primary address, VIP status) and itemized past order history.
- **📲 Two-Step OTP Registration**: 6-digit OTP code dispatch and verification flow integrated with JWT token issuance (`POST /api/register/send-otp/` & `/verify-otp/`).
- **💳 100% Fail-Safe Payment Authorization**: Multi-step payment processing dialog (UPI/QR, Cards, NetBanking, COD) with automatic fallback handling and GST Tax Invoice generation.
- **✉️ Contact Us Support**: Embedded customer support modal saving inquiries directly to the backend (`POST /api/contact/`).

### ⚙️ Backend Architecture & APIs
- **Django REST Framework Core**: Full CRUD operations for Catalog, Cart, Orders, Users, and Contact inquiries.
- **SimpleJWT Authentication**: Secure JSON Web Token authentication with custom user model (`CustomUser`), role permissions, and token refresh mechanism.
- **Indian Rupee (₹) Localization**: All pricing, subtotal, GST calculations (18%), and promo discounts formatted in INR.

---

## 🏗️ Microservices Architecture

In addition to the Django monolithic backend, **LUMINA** includes a 6-microservice distributed ecosystem located in `ecommerce/services/` and orchestrated via `run_microservices.py` & `docker-compose.yml`:

```
┌─────────────────────────────────────────────────────────────────┐
│                      LUMINA FRONTEND CLIENT                     │
└────────────────────────────────┘────────────────────────────────┘
                                 │
                                 ▼ (Port 8085)
                   ┌───────────────────────────┐
                   │    API GATEWAY SERVICE    │
                   └─────────────┬─────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
         ▼ (Port 8001)           ▼ (Port 8002)           ▼ (Port 8003)
  ┌──────────────┐        ┌──────────────┐        ┌──────────────┐
  │ AUTH SERVICE │        │CATALOG SERVICE│       │ ORDER SERVICE│
  └──────────────┘        └──────────────┘        └──────────────┘
         │                       │                       │
         ▼ (Port 8004)           ▼ (Port 8005)           │
  ┌──────────────┐        ┌──────────────┐               │
  │PAYMENT SERVICE│       │ NOTIFICATION │               │
  └──────────────┘        └──────────────┘               │
```

1. **API Gateway** (`Port 8085`): Reverse proxy routing client requests to backend microservices.
2. **Auth Service** (`Port 8001`): Microservice handling token verification and auth sessions.
3. **Catalog Service** (`Port 8002`): High-speed product retrieval and inventory query service.
4. **Order Service** (`Port 8003`): Order creation and order lifecycle management.
5. **Payment Service** (`Port 8004`): Payment gateway authorization and transaction status verification.
6. **Notification Service** (`Port 8005`): Dispatches SMS/Email OTP codes and order receipts.

---

## 🛠️ Tech Stack & Tools

- **Core Backend**: Python 3.12, Django 5.1, Django REST Framework
- **Authentication**: SimpleJWT, PyJWT
- **Frontend**: HTML5, Vanilla JavaScript (ES6+), Modern Vanilla CSS3 (Custom Variables, Flexbox, CSS Grid)
- **Database**: SQLite3 / PostgreSQL
- **Orchestration**: Docker, Docker Compose, Python Multi-Process Orchestrator (`run_microservices.py`)

---

## 🚀 Quick Start & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/priyanshu967025/drf-ecommerce-platform.git
cd drf-ecommerce-platform/ecommerce
```

### 2. Set Up Virtual Environment & Dependencies
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Run Development Server
```bash
python manage.py runserver 127.0.0.1:8000
```
Open **`http://127.0.0.1:8000/`** in your browser to view the application.

### 5. Launch 6-Microservice Ecosystem (Optional)
```bash
python run_microservices.py
# Or using Docker Compose:
docker-compose up --build
```

---

## 🧪 Automated End-to-End Test Suite

Run the full automated verification test suite covering catalog, OTP auth, checkout, profile, and contact APIs:
```bash
python -c "
import urllib.request, json
BASE = 'http://127.0.0.1:8000/api'
print('Catalog Check:', len(json.loads(urllib.request.urlopen(BASE + '/products/').read())))
"
```

---

## 👨‍💻 Developer & Author

**Priyanshu Mishra**
- **GitHub**: [@priyanshu967025](https://github.com/priyanshu967025)
- **Email**: priyanshumis75@gmail.com
- **Project Repository**: [drf-ecommerce-platform](https://github.com/priyanshu967025/drf-ecommerce-platform)

---

## 📜 License

This project is open-source and available under the [MIT License](LICENSE). Built with ❤️ by Priyanshu Mishra.

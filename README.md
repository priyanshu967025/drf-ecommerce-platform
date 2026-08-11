# ✦ LUMINA — Full-Stack E-Commerce & Microservices Ecosystem

[![Author](https://img.shields.io/badge/Author-Priyanshu%20Mishra-brightgreen?style=for-the-badge&logo=github)](https://github.com/priyanshu967025)
[![Backend](https://img.shields.io/badge/Backend-Django%205.1%20%7C%20DRF-092E20?style=for-the-badge&logo=django)](https://www.djangoproject.com/)
[![AI Engine](https://img.shields.io/badge/AI%20Engine-LangGraph%20%7C%20Groq%20LLaMA%203.3%2070B-7C3AED?style=for-the-badge&logo=openai)](https://groq.com/)
[![Architecture](https://img.shields.io/badge/Architecture-6--Microservice%20Ecosystem-blueviolet?style=for-the-badge)](#-microservices-architecture)
[![API Docs](https://img.shields.io/badge/API%20Docs-Swagger%20UI%20%7C%20ReDoc-009688?style=for-the-badge&logo=swagger)](http://127.0.0.1:8000/swagger/)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

**LUMINA** is an enterprise-grade, high-performance E-Commerce & AI Shopping platform built from scratch by **Priyanshu Mishra**. It features a monolithic **Django REST Framework** backend, an **AI Shopping Assistant** (powered by **LangGraph**, **Groq LLaMA 3.3 70B**, and **Sentence Transformers**), an **Obsidian Dark Glassmorphism SPA Frontend**, and a parallel **6-Microservice Distributed Ecosystem** orchestrated via Docker & Python.

---

## 📸 Live Application Preview

![LUMINA Live Application Banner](ecommerce/static/images/lumina_preview.png)

---

## 🌟 Key Features & Architecture Highlights

### 🤖 Gen AI Shopping Assistant & Semantic Search
- **LangGraph Multi-Step Reasoning**: AI Agent powered by `llama-3.3-70b-versatile` that reasons over user queries, executes callable **MCP (Model Context Protocol) tools**, and manages shopping cart actions.
- **Vector Embedding Engine**: Built using `sentence-transformers/all-MiniLM-L6-v2` to compute **384-dimensional cosine similarity embeddings** for instant natural language semantic search (e.g., *"headphones under 3000"*).
- **Auto-Updating Embedding Index**: Integrated with Django Signals (`post_save` & `post_delete`) to keep vector embeddings in sync with product updates.

### 🎨 Obsidian Dark Glassmorphism Frontend (SPA)
- **Modern Design System**: Built with modern Vanilla CSS3 custom properties, glassmorphism cards, glowing neon accents, and responsive layout.
- **Triple Theme Switcher**: Instant switching between **Light ☀️**, **Dark 🌙**, and **Cyberpunk ⚡** modes without page reload.
- **Dedicated Product Detail Pages (PDP)**: Hash-based routing (`#product-<id>`), multi-angle gallery, technical specs, customer reviews, and quick buy options.
- **Interactive Drawer Controls**: Slide-out Shopping Bag with promo discounts (`LUMINA10`, `VIP20`), free shipping progress bar, and floating AI chat panel.

### ⚙️ Production Backend & APIs
- **SimpleJWT Authentication**: Secure JSON Web Token auth with token rotation, refresh mechanisms, and token blacklisting on logout.
- **Two-Step OTP Registration**: 6-digit OTP verification flow (`/api/register/send-otp/` & `/verify-otp/`).
- **Interactive Swagger UI & ReDoc**: Complete OpenAPI 2.0 interactive API documentation at `/swagger/` and `/redoc/`.

---

## 🖼️ Product Showcase Gallery

| Sequoia Musico ANC | Surface Spatial Headset | X-Bud Pro Wireless |
| :---: | :---: | :---: |
| ![Sequoia Musico](ecommerce/static/images/hero_headphones.png) | ![Surface Headset](ecommerce/static/images/spatial_headset.png) | ![X-Bud Earbuds](ecommerce/static/images/xbud_earbuds.png) |
| *Active Noise Cancellation* | *3D Spatial Audio Tracking* | *Ergonomic True-Wireless* |

---

## 🏗️ System Architecture Diagrams

### 1. High-Level Hybrid System Architecture

```mermaid
graph TD
    Client["💻 Client Frontend (Vanilla JS SPA)"]
    
    subgraph Django Monolith ["Django REST Framework Backend (Port 8000)"]
        API["Django REST API (/api/*)"]
        AUTH["SimpleJWT Auth & CustomUser"]
        ORM["Django ORM Models"]
        DB[("SQLite3 / PostgreSQL")]
    end

    subgraph AIEngine ["AI Engine Module"]
        AGENT["LangGraph Agent (StateGraph)"]
        EMBED["Sentence Transformers (all-MiniLM-L6-v2)"]
        LLM["Groq Cloud LLM (LLaMA 3.3 70B)"]
    end

    Client -->|REST Requests| API
    API --> AUTH
    API --> ORM
    ORM --> DB
    API -->|AI Chat / Search| AGENT
    AGENT --> EMBED
    AGENT --> LLM
```

---

### 2. 6-Microservice Distributed Architecture

In addition to the Monolithic core, **LUMINA** includes a standalone **6-Microservice Distributed Architecture** located in `ecommerce/services/` for cloud scalability and containerized deployment:

```mermaid
graph TD
    Client["Client Request"] --> Gateway["API Gateway Service (Port 8085)"]
    
    Gateway -->|/services/auth| Auth["Auth Microservice (Port 8001)"]
    Gateway -->|/services/catalog| Catalog["Catalog Microservice (Port 8002)"]
    Gateway -->|/services/order| Order["Order Microservice (Port 8003)"]
    
    Auth -->|Authorize| Payment["Payment Microservice (Port 8004)"]
    Order -->|Events| Notif["Notification Microservice (Port 8005)"]
```

| Microservice | Port | Responsibilities |
| :--- | :---: | :--- |
| **API Gateway** | `8085` | Reverse proxy routing, header propagation, circuit breaker simulation |
| **Auth Service** | `8001` | User registration, authentication, JWT token issuance |
| **Catalog Service** | `8002` | High-speed product retrieval & real-time inventory query |
| **Order Service** | `8003` | Order creation, GST calculation (18%), checkout management |
| **Payment Service** | `8004` | Payment authorization (UPI, Cards, NetBanking, COD) & receipts |
| **Notification Service**| `8005` | Async dispatch of email order receipts & SMS alerts |

---

## 📜 Interactive API Documentation

LUMINA provides full interactive API documentation automatically generated via `drf-yasg`:

- **Swagger UI**: [`http://127.0.0.1:8000/swagger/`](http://127.0.0.1:8000/swagger/) *(Interactive API testing with Bearer authorization)*
- **ReDoc View**: [`http://127.0.0.1:8000/redoc/`](http://127.0.0.1:8000/redoc/) *(Clean 3-column specification viewer)*

---

## 🛠️ Tech Stack

- **Backend**: Python 3.12, Django 5.1, Django REST Framework
- **AI & ML**: LangGraph, LangChain, Groq LLaMA 3.3 70B, Sentence Transformers, NumPy
- **Authentication**: SimpleJWT, PyJWT, OTP Code Verification
- **Frontend**: HTML5, Vanilla JavaScript (ES6+), Modern Vanilla CSS3 (Custom Variables, Flexbox, Grid)
- **Database**: SQLite3 (Development) / PostgreSQL (Production)
- **API Docs**: drf-yasg (OpenAPI 2.0 / Swagger UI)
- **Deployment & Orchestration**: Docker, Docker Compose, Gunicorn, WhiteNoise, Process Orchestrator (`run_microservices.py`)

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

### 3. Configure Environment Variables
Create a `.env` file inside the `ecommerce/` directory:
```env
GROQ_API_KEY=your_groq_api_key_here
DJANGO_SECRET_KEY=your_secret_key_here
DEBUG=True
```

### 4. Run Migrations & Launch Monolith Server
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```
Open **`http://127.0.0.1:8000/`** in your browser.

### 5. Launch 6-Microservice Distributed Ecosystem (Optional)
```bash
# Option A: Python Orchestrator
python run_microservices.py

# Option B: Docker Compose
docker-compose up --build
```

---

## 📘 Comprehensive Study Notes PDF

Detailed 65-page study notes in Hinglish covering full architecture, model diagrams, DRF serializers, AI engine mechanics, 200+ interview questions, and system design patterns are included:
- **LaTeX Source**: `LUMINA_Project_Notes.tex`
- **Compiled PDF**: `LUMINA_Project_Notes.pdf`

---

## 👨‍💻 Author & Developer

**Priyanshu Mishra**
- **GitHub**: [@priyanshu967025](https://github.com/priyanshu967025)
- **Email**: priyanshumis75@gmail.com
- **Repository**: [drf-ecommerce-platform](https://github.com/priyanshu967025/drf-ecommerce-platform)

---

## 📜 License

This project is open-source and available under the [MIT License](LICENSE). Built with ❤️ by Priyanshu Mishra.

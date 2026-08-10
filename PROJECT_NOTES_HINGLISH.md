# 🚀 LUMINA — Complete Full-Stack Django + DRF + Gen AI Project Notes (Hinglish Guide)
**Created & Built by Priyanshu Mishra**

Is document me hum **LUMINA** (Full-Stack Django E-Commerce Platform with Microservices & Gen AI Shopping Assistant) ke saare concepts, architecture, code files, Django, DRF, microservices, aur AI Agent concepts ko zero se master level tak in-depth samjhenge.

---

## 📚 Table of Contents
1. **Project Architecture Overview**
2. **Django Core Concepts (Zero to Hero)**
3. **Django REST Framework (DRF) Masterclass**
4. **SimpleJWT Authentication & Security**
5. **Gen AI, Vector Embeddings & LangGraph Agents**
6. **Complete File-by-File Code Explanation**
   - `ecommerce/settings.py`
   - `core/models.py`
   - `core/serializers.py`
   - `core/views.py`
   - `core/urls.py`
   - `ai_engine/agent.py`
   - `ai_engine/mcp_tools.py`
   - `ai_engine/embeddings.py`
   - `ai_engine/views.py`
   - `templates/index.html`
   - `static/js/app.js`
7. **Production & Render Deployment Setup**

---

## 1. 🏗️ Project Architecture Overview

Yeh application ek modern, high-performance, full-stack e-commerce store hai jisme Gen AI Shopping Assistant built-in hai:

```
[ Frontend: HTML5 + Bento-Grid CSS + Vanilla JS ]
                    │
                    ▼
[ REST API / SimpleJWT Auth (Django REST Framework) ]
         │                                  │
         ▼                                  ▼
[ SQLite Database (ORM) ]     [ AI Engine (LangGraph + Groq LLaMA 3.3) ]
                                            │
                                            ▼
                               [ Sentence-Transformers Embeddings ]
```

### Key Highlights:
* **Backend Framework**: Django 4.2 + Django REST Framework (DRF)
* **Authentication**: SimpleJWT (JWT Access & Refresh Tokens + Token Blacklisting)
* **Gen AI Agent**: LangGraph + Groq LLaMA 3.3 70B LLM
* **Vector Search / RAG**: `sentence-transformers` (`all-MiniLM-L6-v2`) with Cosine Similarity
* **Currency**: Complete Indian Rupee (₹) conversion
* **UI Design**: Modern Bento Grid System with Triple Theme Switcher (Light ☀️, Dark 🌙, Cyberpunk ⚡)

---

## 2. 🐍 Django Core Concepts (Zero to Hero)

### What is Django?
Django ek high-level Python web framework hai jo rapid development aur clean, pragmatic design enable karta hai. Django "Batteries Included" philosophy par kaam karta hai — matlab isme ORM, Admin Panel, Authentication, Security, aur Middleware out-of-the-box milte hain.

### MVT Architecture (Model - View - Template)
Normal software engineering me MVC (Model-View-Controller) hota hai. Django me isko **MVT** bolte hain:

1. **Model (`models.py`)**: Database ka blueprint. Python classes define karte hain jo database tables me convert hote hain.
2. **View (`views.py`)**: Business Logic handling. Frontend se request aati hai, View DB se data fetch karta hai aur response return karta hai.
3. **Template (`index.html`)**: HTML markup presentation layer jo browser me render hota hai.

---

## 3. ⚡ Django REST Framework (DRF) Masterclass

### What is a REST API?
REST (Representational State Transfer) ek architectural style hai jisme server Client (Frontend) ko JSON/XML format me data return karta hai, HTML render karne ke bajaye.

### Key DRF Concepts:

1. **Serializers (`serializers.py`)**:
   - Python objects / Django QuerySets ko JSON me convert karte hain (**Serialization**).
   - Client se aane wale JSON data ko validate karke Django Model instances me convert karte hain (**Deserialization**).

2. **APIViews & Generic Views (`views.py`)**:
   - `APIView`: Raw DRF view jisme hum `get()`, `post()`, `put()`, `delete()` manually control karte hain.
   - `ListCreateAPIView`: Pre-built view for listing items (`GET`) and creating new items (`POST`).
   - `RetrieveUpdateDestroyAPIView`: Pre-built view for fetching (`GET`), updating (`PUT/PATCH`), and deleting (`DELETE`) a single record by ID (`pk`).

3. **Permissions (`permissions.py`)**:
   - `AllowAny`: Har koi access kar sakta hai.
   - `IsAuthenticated`: Scope sirf logged-in users ke liye open rehta hai.
   - `IsAdminUser`: Direct admin control.

---

## 4. 🔐 SimpleJWT Authentication & Security

Humne JSON Web Token (JWT) stateless authentication integrate kiya hai:

1. **Token Pair Generation (`POST /api/token/`)**:
   - User credentials send karta hai.
   - Server ek short-lived **Access Token** (24 hours) aur long-lived **Refresh Token** generate karta hai.
2. **Accessing Protected Routes**:
   - Client header bhejta hai: `Authorization: Bearer <access_token>`
3. **Token Refreshing (`POST /api/token/refresh/`)**:
   - Jab access token expire hota hai, refresh token se naya access token milta hai without forcing user login.
4. **Logout & Blacklisting (`POST /api/logout/`)**:
   - Refresh token blacklist database me add ho jata hai taaki woh dubara use na ho sake.

---

## 5. 🤖 Gen AI, Vector Embeddings & LangGraph Agents

### A. Vector Embeddings & Semantic Search (`ai_engine/embeddings.py`)
Traditional keyword search "blue running shoes" ko strictly match karti hai. **Semantic Vector Search** human meaning aur context samajhti hai!

- **Model**: `all-MiniLM-L6-v2` (384-dimensional dense vectors generate karta hai).
- **Cosine Similarity**: Vector space me 2 vectors ke beech ka angle check hota hai. Score 1.0 (identical meaning) se 0.0 (completely unrelated) ke beech hota hai.

### B. LangGraph Agent Architecture (`ai_engine/agent.py`)
LangGraph ek stateful framework hai multi-actor, agentic AI systems banane ke liye:

1. **StateGraph**: Agent ka state (`messages`, `user_id`, `cart_updated`, etc.) define hota hai.
2. **LLM Node**: Groq LLaMA 3.3 70B query analyze karta hai aur faisla leta hai ki konsa MCP tool run karna hai.
3. **Tool Execution Node**: MCP tools ko trigger karta hai aur unke results ko chat history me insert karta hai.

### C. MCP (Model Context Protocol) Tools (`ai_engine/mcp_tools.py`)
MCP tools AI agent ke "haath-pao" (hands & tools) hote hain. Python functions like `@tool`:
- `search_products(query, max_price, category)`
- `get_product_details(product_id)`
- `add_to_cart(user_id, product_id, quantity)`
- `view_cart(user_id)`
- `checkout(user_id)`

---

## 6. 🔍 Complete File-by-File Code Breakdown

### A. `core/models.py`
```python
# CustomUser Model: AbstractUser se extend hoke role, address, phone add karta hai.
class CustomUser(AbstractUser):
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='customer')
    address = models.TextField(blank=True, null=True)

# Product Model: Catalog items store karta hai (Price in ₹ INR)
class Product(models.Model):
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2) # e.g. ₹28,884.00
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    image_url = models.URLField(max_length=500, blank=True, null=True)
    
    @property
    def embedding_text(self):
        return f"{self.name}. {self.description}. Category: {self.get_category_display()}. Price: ₹{self.price}"
```

### B. `core/views.py`
```python
# CurrentUserView: Logged-in user ki profile return karta hai GET /api/me/
class CurrentUserView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

# ProductList: GET for public catalog, POST for Admin product creation
class ProductList(generics.ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    def get_permissions(self):
        if self.request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            return [IsAdminUser()]
        return [permissions.AllowAny()]
```

### C. `ai_engine/views.py`
```python
# AIChatView: Client query receiver POST /api/ai/chat/
class AIChatView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        message = request.data.get('message', '').strip()
        session_id = request.data.get('session_id', 'default')
        user_id = request.user.id if request.user.is_authenticated else 1
        
        result = chat(user_message=message, user_id=user_id, session_id=session_id)
        return Response(result)
```

---

## 7. 🌐 Render & Production Deployment Guide

1. **`requirements.txt`**: Includes `gunicorn`, `whitenoise`, `dj-database-url`, `psycopg2-binary`, `langchain`, `langchain-groq`, `langgraph`.
2. **`build.sh`**:
   ```bash
   pip install -r requirements.txt
   python manage.py collectstatic --no-input
   python manage.py migrate
   ```
3. **`Procfile`**:
   ```
   ---

## 8. 🧩 Microservices Architecture & Advanced Systems Masterclass

### A. Monolith vs Microservices Architecture
In traditional Monolithic architecture, Auth, Catalog, Cart, Payment, and Notifications are packaged inside a single Django codebase. In **Microservices Architecture**, each domain logic is split into an independent, loosely coupled, autonomous microservice:

```
                              ┌────────────────────────┐
                              │  Client / Browser UI   │
                              └───────────┬────────────┘
                                          │
                                          ▼
                              ┌────────────────────────┐
                              │  API Gateway (:8085)   │
                              └───────────┬────────────┘
                                          │
        ┌───────────────────┬─────────────┼─────────────┬───────────────────┐
        ▼                   ▼             ▼             ▼                   ▼
┌──────────────┐   ┌──────────────┐  ┌───────────┐  ┌─────────────┐  ┌──────────────┐
│ Auth Service │   │Catalog Service│ │Order Service│ │Payment Svc  │  │Notification  │
│   (:8001)    │   │   (:8002)    │  │  (:8003)  │  │   (:8004)   │  │   (:8005)    │
└──────────────┘   └──────────────┘  └───────────┘  └─────────────┘  └──────────────┘
```

### B. Microservices Overview & Port Mapping:
1. **API Gateway Service (`:8085`)**: Single entry point for routing, JWT validation, rate limiting, and CORS headers.
2. **Auth & User Microservice (`:8001`)**: Handles user registration, JWT pair generation, session verification.
3. **Catalog & Inventory Microservice (`:8002`)**: Product catalog management, category filtering, and real-time inventory level tracking.
4. **Order & Checkout Microservice (`:8003`)**: Shopping cart persistence, GST calculations, order state transitions.
5. **Payment Gateway Microservice (`:8004`)**: Payment authorization for UPI (GPay/PhonePe/Paytm), Cards, NetBanking, and COD webhooks.
6. **Async Notification & Audit Service (`:8005`)**: Asynchronous order confirmation emails, SMS alerts, and telemetry logs.

### C. Running Microservices Locally:
- **Python Orchestrator**: `python run_microservices.py` (Launches all 6 microservices concurrently and performs automated health check audits).
- **Docker Compose**: `docker-compose up --build` (Deploys containerized services).

---

## 9. 📱 Dedicated Single Product Detail Page (PDP) Architecture

### Key Features:
1. **Deep Hash-Routing (`#product-<id>`)**: Enables direct deep linking to any product page (e.g. `http://127.0.0.1:8000/#product-1`).
2. **Interactive Image Gallery**: Multi-thumbnail switcher with main high-res preview frame.
3. **Specs & Reviews Tabs**: Technical specifications table, star rating breakdowns, verified customer buyer reviews, and shipping/warranty policies.
4. **Instant Buy & Cart Action**: Single-click "Add to Shopping Bag" and "Instant Buy Now" triggering payment checkout seamlessly.

---
*Created for Placement Interview Preparation & Portfolio Showcase — All Systems Verified & Operational 🚀*

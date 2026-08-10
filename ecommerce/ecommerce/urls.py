"""
URL configuration for ecommerce project — Enhanced with AI Engine.

Routes:
  /              → Frontend (AI-powered shopping UI)
  /admin/        → Django admin
  /api/          → Core REST API (products, cart, orders, users)
  /api/ai/       → AI Engine (chat, search, embeddings)
  /api/token/    → JWT authentication
  /swagger/      → API documentation (Swagger UI)
  /redoc/        → API documentation (ReDoc)
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

schema_view = get_schema_view(
    openapi.Info(
        title="ShopAI — E-commerce API",
        default_version='v1',
        description="AI-powered E-commerce Platform API with LangGraph Agent, MCP Tools, and Semantic Search.\n\n"
                    "## AI Endpoints\n"
                    "- `POST /api/ai/chat/` — Chat with AI shopping assistant\n"
                    "- `POST /api/ai/search/` — Semantic product search\n"
                    "- `POST /api/ai/rebuild-embeddings/` — Rebuild product embeddings\n",
        terms_of_service="https://www.google.com/policies/terms/",
        contact=openapi.Contact(email="your-email@example.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    # Frontend
    path('', TemplateView.as_view(template_name='index.html'), name='home'),

    # Admin
    path('admin/', admin.site.urls),

    # Core API
    path('api/', include('core.urls')),

    # AI Engine API
    path('api/ai/', include('ai_engine.urls')),

    # JWT Authentication
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),

    # API Documentation
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

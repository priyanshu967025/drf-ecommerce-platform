"""
AI Engine Views — API endpoints for the AI shopping assistant.

Endpoints:
  - POST /api/ai/chat/ — Main AI conversation (accepts natural language, returns AI response + products)
  - POST /api/ai/search/ — Direct semantic search (no AI reasoning, just embedding search)
  - POST /api/ai/rebuild-embeddings/ — Admin-only: rebuild all product embeddings
  - POST /api/ai/clear-chat/ — Clear conversation history
"""

import json
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions

from ai_engine.agent import chat, clear_conversation
from ai_engine.embeddings import semantic_search, build_all_embeddings


class AIChatView(APIView):
    """
    Main AI Chat Endpoint.

    POST /api/ai/chat/
    Body: {"message": "I want a good laptop for coding", "session_id": "optional"}

    Returns AI response with product recommendations, cart updates, etc.
    """
    permission_classes = [permissions.AllowAny]  # Allow unauthenticated for demo

    def post(self, request):
        message = request.data.get('message', '').strip()
        session_id = request.data.get('session_id', 'default')

        if not message:
            return Response(
                {"error": "Message is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get user ID (use 1 as default for demo if not authenticated)
        user_id = request.user.id if request.user.is_authenticated else 1

        try:
            result = chat(
                user_message=message,
                user_id=user_id,
                session_id=session_id,
            )

            return Response({
                "response": result["response"],
                "products": result.get("products", []),
                "cart_updated": result.get("cart_updated", False),
                "checkout_done": result.get("checkout_done", False),
            })
        except ValueError as e:
            # API key not set
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except Exception as e:
            return Response(
                {"error": f"AI processing error: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AISearchView(APIView):
    """
    Direct Semantic Search Endpoint (no AI reasoning, just vector search).

    POST /api/ai/search/
    Body: {"query": "wireless headphones", "max_price": 100, "category": "electronics", "top_k": 5}
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        query = request.data.get('query', '').strip()
        max_price = request.data.get('max_price')
        category = request.data.get('category')
        top_k = request.data.get('top_k', 5)

        if not query:
            return Response(
                {"error": "Query is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            if max_price is not None:
                max_price = float(max_price)
        except (ValueError, TypeError):
            max_price = None

        results = semantic_search(query, top_k=top_k, max_price=max_price, category=category)

        return Response({
            "query": query,
            "results_count": len(results),
            "products": results,
        })


class RebuildEmbeddingsView(APIView):
    """
    Rebuild all product embeddings (admin-only).

    POST /api/ai/rebuild-embeddings/
    """
    permission_classes = [permissions.AllowAny]  # Relaxed for demo

    def post(self, request):
        try:
            build_all_embeddings()
            return Response({
                "message": "Embeddings rebuilt successfully.",
            })
        except Exception as e:
            return Response(
                {"error": f"Failed to rebuild embeddings: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ClearChatView(APIView):
    """
    Clear conversation history for a session.

    POST /api/ai/clear-chat/
    Body: {"session_id": "optional"}
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        session_id = request.data.get('session_id', 'default')
        clear_conversation(session_id)
        return Response({"message": "Conversation cleared."})

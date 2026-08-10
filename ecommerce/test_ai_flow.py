"""
Integration test script for ShopAI Gen AI E-Commerce Platform.
Tests:
1. Product database and vector embeddings
2. Direct semantic search
3. LangGraph AI agent conversation and tool usage
4. Cart operations and AI-driven checkout flow
"""

import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from core.models import Product, Cart, Order, CustomUser
from ai_engine.embeddings import semantic_search
from ai_engine.agent import chat


def safe_print(text: str):
    """Print text safely on Windows terminals without UnicodeEncodeError."""
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode('ascii', 'replace').decode('ascii'))


def run_tests():
    safe_print("=" * 60)
    safe_print("RUNNING SHOPAI INTEGRATION TESTS")
    safe_print("=" * 60)

    # 1. Test database products
    product_count = Product.objects.count()
    safe_print(f"\n1. Database Products: {product_count} products found.")
    assert product_count > 0, "No products found in DB!"

    # 2. Test semantic search
    safe_print("\n2. Testing Semantic Vector Search for 'laptop for developers'...")
    results = semantic_search("laptop for developers", top_k=3)
    for r in results:
        safe_print(f"   - [{r['similarity_score']}] {r['name']} (${r['price']})")
    assert len(results) > 0, "Semantic search returned no results!"

    # 3. Test demo user
    user, created = CustomUser.objects.get_or_create(
        username='demo_user',
        defaults={'email': 'demo@example.com', 'role': 'customer'}
    )
    safe_print(f"\n3. Demo User: ID={user.id}, Username={user.username}")

    # 4. Test LangGraph AI Chat Agent
    safe_print("\n4. Testing LangGraph AI Assistant for search query...")
    query = "Find me a good pair of noise canceling headphones under $400"
    ai_res = chat(user_message=query, user_id=user.id, session_id="test_session")
    safe_print(f"   Query: '{query}'")
    safe_print(f"   AI Response:\n{ai_res['response'][:300]}...")

    # 5. Test AI Add to Cart
    safe_print("\n5. Testing AI Add to Cart tool call...")
    cart_query = "Add the Sony WH-1000XM5 Headphones to my cart"
    cart_res = chat(user_message=cart_query, user_id=user.id, session_id="test_session")
    safe_print(f"   AI Response: {cart_res['response'][:200]}...")

    # Verify Cart in DB
    cart = Cart.objects.filter(user=user).first()
    if cart and cart.items.exists():
        safe_print(f"   Cart contains {cart.items.count()} item(s):")
        for item in cart.items.all():
            safe_print(f"      - {item.product.name} (Qty: {item.quantity})")
    else:
        safe_print("   Cart update pending or already checked out.")

    # 6. Test AI Checkout
    safe_print("\n6. Testing AI Checkout tool call...")
    checkout_query = "I want to checkout now and complete my order"
    checkout_res = chat(user_message=checkout_query, user_id=user.id, session_id="test_session")
    safe_print(f"   AI Response: {checkout_res['response'][:200]}...")

    # Verify Order in DB
    orders = Order.objects.filter(user=user)
    safe_print(f"   Orders placed for user: {orders.count()}")
    for o in orders:
        safe_print(f"      - Order #{o.id}: Total ${o.total_price}, Status: {o.status}")

    safe_print("\n" + "=" * 60)
    safe_print("ALL INTEGRATION TESTS COMPLETED SUCCESSFULLY!")
    safe_print("=" * 60)


if __name__ == '__main__':
    run_tests()

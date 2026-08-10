"""
MCP (Model Context Protocol) Tools — Defines tools that the LangGraph agent can call.

These tools wrap Django ORM operations and the embedding engine,
exposing them as callable functions for the AI agent.

Tools:
  - search_products: Semantic search using embeddings
  - get_product_details: Fetch full product info by ID
  - add_to_cart: Add product to user's cart
  - view_cart: View current cart contents
  - remove_from_cart: Remove item from cart
  - checkout: Place order from cart items
"""

from langchain_core.tools import tool
from typing import Optional


@tool
def search_products(query: str, max_price: float = 0.0, category: str = "", top_k: int = 5) -> str:
    """
    Search for products using natural language semantic search.
    Use this when the user wants to find products matching a description.

    Args:
        query: Natural language query description of products to find
        max_price: Maximum price filter in INR (0 means no price filter)
        category: Category filter string (electronics, clothing, books, home, sports, beauty)
        top_k: Number of matching products to return (default 5)
    """
    import json
    from ai_engine.embeddings import semantic_search

    price_filter = max_price if max_price > 0 else None
    cat_filter = category if category else None
    results = semantic_search(query, top_k=top_k, max_price=price_filter, category=cat_filter)

    if not results:
        return json.dumps({"message": "No products found matching your query.", "products": []})

    return json.dumps({
        "message": f"Found {len(results)} matching products.",
        "products": results
    })


@tool
def get_product_details(product_id: int) -> str:
    """
    Get detailed information about a specific product by its ID.
    Use this when the user asks about a specific product.

    Args:
        product_id: The ID of the product to retrieve

    Returns:
        JSON string with full product details
    """
    import json
    from core.models import Product

    try:
        product = Product.objects.get(id=product_id)
        return json.dumps({
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": str(product.price),
            "category": product.get_category_display(),
            "stock": product.stock,
            "image": product.image.url if product.image else None,
            "in_stock": product.stock > 0,
        })
    except Product.DoesNotExist:
        return json.dumps({"error": f"Product with ID {product_id} not found."})


@tool
def add_to_cart(user_id: int, product_id: int, quantity: int = 1) -> str:
    """
    Add a product to the user's shopping cart.
    Use this when the user wants to add a product to their cart or buy something.

    Args:
        user_id: The ID of the user
        product_id: The ID of the product to add
        quantity: How many to add (default 1)

    Returns:
        JSON string confirming the cart update
    """
    import json
    from core.models import Product, Cart, CartItem, CustomUser

    try:
        user = CustomUser.objects.get(id=user_id)
        product = Product.objects.get(id=product_id)

        if product.stock < quantity:
            return json.dumps({
                "success": False,
                "error": f"Not enough stock. Only {product.stock} available."
            })

        # Get or create the user's cart
        cart, _ = Cart.objects.get_or_create(user=user)

        # Check if product already in cart
        existing_items = cart.items.filter(product=product)
        if existing_items.exists():
            cart_item = existing_items.first()
            cart_item.quantity += quantity
            cart_item.save()
        else:
            cart_item = CartItem.objects.create(product=product, quantity=quantity)
            cart.items.add(cart_item)

        # Calculate total
        total = sum(
            float(item.product.price) * item.quantity
            for item in cart.items.all()
        )

        return json.dumps({
            "success": True,
            "message": f"Added {quantity}x '{product.name}' to cart.",
            "cart_total": f"{total:.2f}",
            "cart_item_count": cart.items.count(),
        })
    except CustomUser.DoesNotExist:
        return json.dumps({"success": False, "error": "User not found."})
    except Product.DoesNotExist:
        return json.dumps({"success": False, "error": "Product not found."})


@tool
def view_cart(user_id: int) -> str:
    """
    View the contents of the user's shopping cart.
    Use this when the user wants to see what's in their cart.

    Args:
        user_id: The ID of the user

    Returns:
        JSON string with cart contents and total
    """
    import json
    from core.models import Cart, CustomUser

    try:
        user = CustomUser.objects.get(id=user_id)
        cart = Cart.objects.filter(user=user).first()

        if not cart or not cart.items.exists():
            return json.dumps({
                "message": "Your cart is empty.",
                "items": [],
                "total": "0.00"
            })

        items = []
        total = 0
        for item in cart.items.all():
            item_total = float(item.product.price) * item.quantity
            total += item_total
            items.append({
                "product_id": item.product.id,
                "name": item.product.name,
                "price": str(item.product.price),
                "quantity": item.quantity,
                "item_total": f"{item_total:.2f}",
                "image": item.product.image.url if item.product.image else None,
            })

        return json.dumps({
            "message": f"You have {len(items)} item(s) in your cart.",
            "items": items,
            "total": f"{total:.2f}",
        })
    except CustomUser.DoesNotExist:
        return json.dumps({"error": "User not found."})


@tool
def remove_from_cart(user_id: int, product_id: int) -> str:
    """
    Remove a product from the user's shopping cart.
    Use this when the user wants to remove an item from their cart.

    Args:
        user_id: The ID of the user
        product_id: The ID of the product to remove

    Returns:
        JSON string confirming the removal
    """
    import json
    from core.models import Cart, CustomUser

    try:
        user = CustomUser.objects.get(id=user_id)
        cart = Cart.objects.filter(user=user).first()

        if not cart:
            return json.dumps({"success": False, "error": "Cart not found."})

        removed = False
        for item in cart.items.all():
            if item.product.id == product_id:
                cart.items.remove(item)
                item.delete()
                removed = True
                break

        if removed:
            total = sum(
                float(i.product.price) * i.quantity
                for i in cart.items.all()
            )
            return json.dumps({
                "success": True,
                "message": "Item removed from cart.",
                "cart_total": f"{total:.2f}",
            })
        else:
            return json.dumps({"success": False, "error": "Product not found in cart."})
    except CustomUser.DoesNotExist:
        return json.dumps({"success": False, "error": "User not found."})


@tool
def checkout(user_id: int) -> str:
    """
    Place an order from the user's cart items. This completes the purchase.
    Use this when the user wants to checkout, place an order, or buy everything in their cart.

    Args:
        user_id: The ID of the user

    Returns:
        JSON string with order confirmation details
    """
    import json
    from core.models import Cart, Order, OrderItem, CustomUser

    try:
        user = CustomUser.objects.get(id=user_id)
        cart = Cart.objects.filter(user=user).first()

        if not cart or not cart.items.exists():
            return json.dumps({
                "success": False,
                "error": "Cart is empty. Add items before checkout."
            })

        # Calculate total and check stock
        total = 0
        order_items_data = []
        for item in cart.items.all():
            if item.product.stock < item.quantity:
                return json.dumps({
                    "success": False,
                    "error": f"Not enough stock for '{item.product.name}'. Only {item.product.stock} available."
                })
            item_price = float(item.product.price) * item.quantity
            total += item_price
            order_items_data.append({
                'product': item.product,
                'quantity': item.quantity,
                'price': item.product.price,
            })

        # Create order
        order = Order.objects.create(
            user=user,
            total_price=total,
            status='Pending'
        )

        # Create order items and update stock
        for data in order_items_data:
            order_item = OrderItem.objects.create(
                product=data['product'],
                quantity=data['quantity'],
                price=data['price'],
            )
            order.items.add(order_item)
            # Decrease stock
            data['product'].stock -= data['quantity']
            data['product'].save()

        # Clear the cart
        cart.items.all().delete()

        return json.dumps({
            "success": True,
            "message": f"Order #{order.id} placed successfully!",
            "order_id": order.id,
            "total": f"{total:.2f}",
            "status": "Pending",
            "item_count": len(order_items_data),
        })
    except CustomUser.DoesNotExist:
        return json.dumps({"success": False, "error": "User not found."})


# List of all tools for the agent
ALL_TOOLS = [
    search_products,
    get_product_details,
    add_to_cart,
    view_cart,
    remove_from_cart,
    checkout,
]

"""
Embedding Engine — Generates and searches product embeddings using sentence-transformers.

Uses all-MiniLM-L6-v2 for lightweight, fast embedding generation.
Embeddings stored in a JSON file for simplicity (no external vector DB needed).
Cosine similarity used for semantic search.
"""

import json
import os
import numpy as np
from pathlib import Path

# Lazy-load sentence-transformers to avoid import overhead on every Django request
_model = None
EMBEDDINGS_FILE = Path(__file__).resolve().parent.parent / 'product_embeddings.json'


def get_model():
    """Lazy-load the sentence-transformer model."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer('all-MiniLM-L6-v2')
    return _model


def generate_embedding(text: str) -> list:
    """Generate embedding vector for a given text."""
    model = get_model()
    embedding = model.encode(text, convert_to_numpy=True)
    return embedding.tolist()


def cosine_similarity(vec_a: list, vec_b: list) -> float:
    """Compute cosine similarity between two vectors."""
    a = np.array(vec_a)
    b = np.array(vec_b)
    dot_product = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(dot_product / (norm_a * norm_b))


def build_all_embeddings():
    """
    Build embeddings for ALL products in the database.
    Stores as JSON: {product_id: {text, embedding, metadata}}
    """
    from core.models import Product

    model = get_model()
    products = Product.objects.all()

    if not products.exists():
        print("No products found in database.")
        return

    embeddings_data = {}
    texts = []
    product_list = list(products)

    for product in product_list:
        texts.append(product.embedding_text)

    # Batch encode all texts at once for efficiency
    vectors = model.encode(texts, convert_to_numpy=True, show_progress_bar=True)

    for i, product in enumerate(product_list):
        embeddings_data[str(product.id)] = {
            'text': product.embedding_text,
            'embedding': vectors[i].tolist(),
            'metadata': {
                'id': product.id,
                'name': product.name,
                'description': product.description,
                'price': str(product.price),
                'category': product.category,
                'stock': product.stock,
                'image': product.display_image,
            }
        }

    # Save to JSON file
    with open(EMBEDDINGS_FILE, 'w') as f:
        json.dump(embeddings_data, f, indent=2)

    print(f"Built embeddings for {len(embeddings_data)} products -> {EMBEDDINGS_FILE}")
    return embeddings_data


def load_embeddings() -> dict:
    """Load embeddings from the JSON file."""
    if not EMBEDDINGS_FILE.exists():
        return {}
    with open(EMBEDDINGS_FILE, 'r') as f:
        return json.load(f)


def semantic_search(query: str, top_k: int = 5, max_price: float = None, category: str = None) -> list:
    """
    Search products semantically using cosine similarity.

    Args:
        query: Natural language search query
        top_k: Number of top results to return
        max_price: Optional price filter
        category: Optional category filter

    Returns:
        List of dicts with product metadata and similarity scores
    """
    embeddings_data = load_embeddings()
    if not embeddings_data:
        # Fallback: try to build embeddings first
        build_all_embeddings()
        embeddings_data = load_embeddings()
        if not embeddings_data:
            return []

    # Generate query embedding
    query_embedding = generate_embedding(query)

    # Calculate similarities
    results = []
    for product_id, data in embeddings_data.items():
        similarity = cosine_similarity(query_embedding, data['embedding'])

        metadata = data['metadata']

        # Apply filters
        if max_price is not None and float(metadata['price']) > max_price:
            continue
        if category is not None and metadata['category'].lower() != category.lower():
            continue

        results.append({
            'product_id': metadata['id'],
            'name': metadata['name'],
            'description': metadata['description'],
            'price': metadata['price'],
            'category': metadata['category'],
            'stock': metadata['stock'],
            'image': metadata['image'],
            'similarity_score': round(similarity, 4),
        })

    # Sort by similarity score (descending)
    results.sort(key=lambda x: x['similarity_score'], reverse=True)

    return results[:top_k]


def update_single_embedding(product_id: int):
    """Update embedding for a single product (called on product save)."""
    from core.models import Product

    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return

    embeddings_data = load_embeddings()
    embedding = generate_embedding(product.embedding_text)

    embeddings_data[str(product_id)] = {
        'text': product.embedding_text,
        'embedding': embedding,
        'metadata': {
            'id': product.id,
            'name': product.name,
            'description': product.description,
            'price': str(product.price),
            'category': product.category,
            'stock': product.stock,
            'image': product.display_image,
        }
    }

    with open(EMBEDDINGS_FILE, 'w') as f:
        json.dump(embeddings_data, f, indent=2)


def remove_embedding(product_id: int):
    """Remove embedding for a deleted product."""
    embeddings_data = load_embeddings()
    if str(product_id) in embeddings_data:
        del embeddings_data[str(product_id)]
        with open(EMBEDDINGS_FILE, 'w') as f:
            json.dump(embeddings_data, f, indent=2)

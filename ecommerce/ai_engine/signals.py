"""
Django Signals — Auto-update product embeddings when products change.

Listens for post_save and post_delete on Product model to keep
the embedding index in sync with the database.
"""

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from core.models import Product


@receiver(post_save, sender=Product)
def update_product_embedding(sender, instance, **kwargs):
    """Rebuild embedding for this product when it's created or updated."""
    try:
        from ai_engine.embeddings import update_single_embedding
        update_single_embedding(instance.id)
    except Exception:
        # Don't crash the save if embedding fails
        pass


@receiver(post_delete, sender=Product)
def remove_product_embedding(sender, instance, **kwargs):
    """Remove embedding when a product is deleted."""
    try:
        from ai_engine.embeddings import remove_embedding
        remove_embedding(instance.id)
    except Exception:
        pass

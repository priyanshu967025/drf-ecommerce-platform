"""
Management command to rebuild all product embeddings.
Usage: python manage.py rebuild_embeddings
"""

from django.core.management.base import BaseCommand
from ai_engine.embeddings import build_all_embeddings


class Command(BaseCommand):
    help = 'Rebuild all product vector embeddings for AI semantic search'

    def handle(self, *args, **options):
        self.stdout.write('Rebuilding product embeddings...')
        try:
            build_all_embeddings()
            self.stdout.write(self.style.SUCCESS('[SUCCESS] All embeddings rebuilt successfully!'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'[FAILED]: {e}'))

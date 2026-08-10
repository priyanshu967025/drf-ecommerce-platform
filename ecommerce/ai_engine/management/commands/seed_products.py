"""
Management command to seed the database with 30+ realistic products and high-res image URLs.
Usage: python manage.py seed_products --clear
"""

from django.core.management.base import BaseCommand
from core.models import Product


PRODUCTS = [
    # Electronics & Audio
    {
        "name": "MacBook Pro 16\" M3 Max",
        "description": "Apple MacBook Pro with M3 Max chip, 36GB RAM, 1TB SSD. Liquid Retina XDR display, up to 22 hours battery life.",
        "price": 2499.99, "stock": 15, "category": "electronics",
        "image_url": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Sony WH-1000XM5 Headphones",
        "description": "Industry-leading noise-canceling wireless headphones with Auto NC Optimizer and 30-hour battery life.",
        "price": 348.00, "stock": 50, "category": "electronics",
        "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Samsung Galaxy S24 Ultra",
        "description": "Flagship AI smartphone with 200MP camera, S Pen, titanium frame, and 6.8-inch Dynamic AMOLED 2X screen.",
        "price": 1299.99, "stock": 30, "category": "electronics",
        "image_url": "https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Dell XPS 15 OLED Ultrabook",
        "description": "13th Gen Intel Core i7, 16GB RAM, 512GB SSD, stunning 3.5K OLED touch display in an ultra-thin chassis.",
        "price": 1299.00, "stock": 20, "category": "electronics",
        "image_url": "https://images.unsplash.com/photo-1593642632823-8f785ba67e45?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "iPad Air M2 11-Inch",
        "description": "Apple iPad Air powered by M2 chip, Liquid Retina display, Wi-Fi 6E, compatible with Apple Pencil Pro.",
        "price": 599.00, "stock": 40, "category": "electronics",
        "image_url": "https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Logitech MX Master 3S Mouse",
        "description": "Advanced wireless mouse with 8K DPI glass tracking, MagSpeed electromagnetic scroll wheel, quiet clicks.",
        "price": 99.99, "stock": 100, "category": "electronics",
        "image_url": "https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "JBL Charge 5 Waterproof Speaker",
        "description": "Portable Bluetooth speaker with bold JBL Original Pro Sound, 20 hours playtime, IP67 waterproof & dustproof.",
        "price": 179.95, "stock": 60, "category": "electronics",
        "image_url": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Mechanical RGB Gaming Keyboard",
        "description": "Customizable mechanical keyboard with Cherry MX Red switches, per-key RGB backlight, aircraft aluminum body.",
        "price": 149.99, "stock": 45, "category": "electronics",
        "image_url": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Sony PlayStation 5 Pro Console",
        "description": "Next-generation gaming console with 2TB SSD, ray tracing, 4K 120Hz output, and DualSense wireless controller.",
        "price": 699.99, "stock": 25, "category": "electronics",
        "image_url": "https://images.unsplash.com/photo-1606813907291-d86efa9b94db?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Apple Watch Ultra 2 Titanium",
        "description": "Rugged smart watch built for endurance with dual-frequency GPS, 3000 nits display, 36-hour battery life.",
        "price": 799.00, "stock": 35, "category": "electronics",
        "image_url": "https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Sony Alpha a7 IV Mirrorless Camera",
        "description": "33MP full-frame Exmor R CMOS sensor, 4K 60p video recording, real-time eye autofocus for photo & video.",
        "price": 2498.00, "stock": 12, "category": "electronics",
        "image_url": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=600&auto=format&fit=crop&q=80"
    },

    # Apparel & Footwear
    {
        "name": "Nike Air Max 270 Sneakers",
        "description": "Iconic sneakers with extra-large Air unit for plush cushioning. Lightweight breathable upper.",
        "price": 150.00, "stock": 75, "category": "clothing",
        "image_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Levi's 501 Original Fit Denim",
        "description": "The classic straight-leg selvedge jeans since 1873. Premium cotton denim with button fly.",
        "price": 69.50, "stock": 100, "category": "clothing",
        "image_url": "https://images.unsplash.com/photo-1541099649105-f69ad21f3246?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "North Face Thermoball Jacket",
        "description": "Packable lightweight insulated jacket with synthetic insulation that warm even when wet.",
        "price": 199.00, "stock": 35, "category": "clothing",
        "image_url": "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Handcrafted Leather Crossbody Bag",
        "description": "Full-grain Italian leather crossbody shoulder bag with brass hardware and adjustable strap.",
        "price": 220.00, "stock": 40, "category": "clothing",
        "image_url": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=600&auto=format&fit=crop&q=80"
    },

    # Books
    {
        "name": "Clean Code by Robert C. Martin",
        "description": "Agile software craftsmanship handbook. Learn clean coding principles, refactoring, and design.",
        "price": 39.99, "stock": 200, "category": "books",
        "image_url": "https://images.unsplash.com/photo-1532012197267-da84d127e765?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Designing Data-Intensive Applications",
        "description": "By Martin Kleppmann. Key concepts behind scalable, reliable, and fault-tolerant system architecture.",
        "price": 45.99, "stock": 150, "category": "books",
        "image_url": "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "System Design Interview Vol 2",
        "description": "By Alex Xu. Step-by-step breakdown of real-world system design questions with architectural diagrams.",
        "price": 36.99, "stock": 180, "category": "books",
        "image_url": "https://images.unsplash.com/photo-1512820790803-83ca734da794?w=600&auto=format&fit=crop&q=80"
    },

    # Home & Kitchen
    {
        "name": "Instant Pot Duo 7-in-1 Cooker",
        "description": "6-quart electric pressure cooker, slow cooker, rice cooker, steamer, yogurt maker in one.",
        "price": 89.99, "stock": 55, "category": "home",
        "image_url": "https://images.unsplash.com/photo-1556911220-e15b29be8c8f?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Dyson V15 Cordless Vacuum",
        "description": "Cordless vacuum cleaner with laser dust detection and piezo sensor particle measurement.",
        "price": 749.99, "stock": 25, "category": "home",
        "image_url": "https://images.unsplash.com/photo-1558317374-067fb5f30001?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Nespresso Vertuo Espresso Machine",
        "description": "Centrifusion coffee machine for espresso and large carafe coffee with Aeroccino milk frother.",
        "price": 199.00, "stock": 40, "category": "home",
        "image_url": "https://images.unsplash.com/photo-1517668808822-9ebb02f2a0e6?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Minimalist LED Warm Desk Lamp",
        "description": "Dimmable touch-control LED desk lamp with wireless smartphone charging base.",
        "price": 64.50, "stock": 80, "category": "home",
        "image_url": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Smart HEPA Air Purifier Pro",
        "description": "True HEPA filtration air purifier for large living rooms, removes 99.97% dust, smoke, allergens.",
        "price": 189.00, "stock": 30, "category": "home",
        "image_url": "https://images.unsplash.com/photo-1585771724684-38269d6639fd?w=600&auto=format&fit=crop&q=80"
    },

    # Sports & Fitness
    {
        "name": "Yoga Mat Premium Non-Slip",
        "description": "6mm extra thick eco-friendly TPE yoga mat with body alignment line design and strap.",
        "price": 34.99, "stock": 120, "category": "sports",
        "image_url": "https://images.unsplash.com/photo-1601925260368-ae2f83cf8b7f?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Fitbit Charge 6 Health Tracker",
        "description": "Fitness tracker with built-in GPS, heart rate monitor, stress management tools, 7-day battery.",
        "price": 159.95, "stock": 65, "category": "sports",
        "image_url": "https://images.unsplash.com/photo-1575311373937-040b8e1fd5b6?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Adjustable Dumbbell Set 50lbs",
        "description": "Quick-select adjustable weight dumbbells ranging from 5 to 50 lbs. Compact home workout design.",
        "price": 349.00, "stock": 30, "category": "sports",
        "image_url": "https://images.unsplash.com/photo-1584735935682-2f2b69dff9d2?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "Insulated Stainless Steel Bottle",
        "description": "Double-wall vacuum insulated 32oz water bottle. Keeps drinks cold for 24 hours, hot for 12 hours.",
        "price": 29.99, "stock": 150, "category": "sports",
        "image_url": "https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=600&auto=format&fit=crop&q=80"
    },

    # Beauty & Personal Care
    {
        "name": "Dyson Airwrap Multi-Styler",
        "description": "Coanda air airflow hair styling system that curls, shapes, and smooths without extreme heat.",
        "price": 599.99, "stock": 20, "category": "beauty",
        "image_url": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?w=600&auto=format&fit=crop&q=80"
    },
    {
        "name": "La Roche-Posay SPF 60 Sunscreen",
        "description": "Broad-spectrum oil-free facial sunscreen lotion with antioxidant Cell-Ox Shield technology.",
        "price": 33.50, "stock": 90, "category": "beauty",
        "image_url": "https://images.unsplash.com/photo-1598440947619-2c35fc9aa908?w=600&auto=format&fit=crop&q=80"
    },
]


class Command(BaseCommand):
    help = 'Seed the database with 30+ products and high-res image URLs'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing products before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            count = Product.objects.count()
            Product.objects.all().delete()
            self.stdout.write(self.style.WARNING(f'Deleted {count} existing products.'))

        created_count = 0
        updated_count = 0

        for product_data in PRODUCTS:
            product, created = Product.objects.get_or_create(
                name=product_data['name'],
                defaults=product_data,
            )
            if created:
                created_count += 1
                self.stdout.write(f'  [+] Created: {product.name} (${product.price})')
            else:
                # Update image_url and fields
                product.image_url = product_data.get('image_url')
                product.category = product_data.get('category', product.category)
                product.description = product_data.get('description', product.description)
                product.price = product_data.get('price', product.price)
                product.save()
                updated_count += 1
                self.stdout.write(f'  [~] Updated Image: {product.name}')

        self.stdout.write(self.style.SUCCESS(
            f'\nSeeding complete! Created {created_count} new, updated {updated_count}. '
            f'Total products: {Product.objects.count()}'
        ))

        # Rebuild product embeddings
        self.stdout.write('\nRebuilding product vector embeddings...')
        try:
            from ai_engine.embeddings import build_all_embeddings
            build_all_embeddings()
            self.stdout.write(self.style.SUCCESS('[SUCCESS] Embeddings rebuilt successfully!'))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'[WARNING] Embedding build failed: {e}'))

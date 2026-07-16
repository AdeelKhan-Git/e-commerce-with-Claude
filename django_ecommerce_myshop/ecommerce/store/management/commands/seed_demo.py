import io
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from store.models import Category, Product


def make_placeholder_image(text, size=(600, 400), color=(230, 230, 235)):
    from PIL import Image, ImageDraw
    img = Image.new('RGB', size, color=color)
    draw = ImageDraw.Draw(img)
    draw.text((20, size[1] // 2 - 10), text, fill=(80, 80, 90))
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    return ContentFile(buf.getvalue(), name=f"{text.replace(' ', '_').lower()}.jpg")


class Command(BaseCommand):
    help = "Seed the database with demo categories and products"

    def handle(self, *args, **options):
        data = {
            'Electronics': ['Wireless Headphones', 'Smart Watch', 'Bluetooth Speaker', '4K Action Camera'],
            'Fashion': ['Denim Jacket', 'Running Shoes', 'Leather Wallet', 'Sunglasses'],
            'Home & Living': ['Ceramic Vase Set', 'Scented Candle Trio', 'Throw Blanket', 'Table Lamp'],
        }
        prices = [19.99, 29.99, 49.99, 79.99, 99.99, 149.99]
        i = 0
        for cat_name, products in data.items():
            category, _ = Category.objects.get_or_create(name=cat_name)
            if not category.image:
                category.image.save(f"{cat_name}.jpg", make_placeholder_image(cat_name), save=True)
            for p_name in products:
                if Product.objects.filter(name=p_name).exists():
                    continue
                price = prices[i % len(prices)]
                product = Product(
                    category=category,
                    name=p_name,
                    description=f"A high quality {p_name.lower()} designed for everyday comfort and durability. "
                                 f"Ships fast with a 30-day money back guarantee.",
                    price=price,
                    discount_price=round(price * 0.85, 2) if i % 3 == 0 else None,
                    stock=15 + i,
                    featured=(i % 4 == 0),
                )
                product.image.save(f"{p_name}.jpg", make_placeholder_image(p_name), save=False)
                product.save()
                i += 1
        self.stdout.write(self.style.SUCCESS(f"Seeded {Product.objects.count()} products across {Category.objects.count()} categories."))

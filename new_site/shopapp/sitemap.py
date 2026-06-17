from django.contrib.sitemaps import Sitemap

from shopapp.models import Product


class ShopSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8
    def items(self):
        return Product.objects.filter(archived=False).order_by("-created_at")

    def lastmode(self, obj:Product):
        return obj.created_at


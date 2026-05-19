from django.contrib import admin
from django.db.models import QuerySet
from django.http import HttpRequest

from .models import Product, Order, ProductImage
from .admin_mixins import ExportAsCSVMixin



class OrderInLine(admin.TabularInline):
    model = Product.orders.through


class ProductInLine(admin.StackedInline):
    model = ProductImage

@admin.action(description="Archive products")
def mark_archived(modeladmin: admin.ModelAdmin,request: HttpRequest, queryset:QuerySet):
    queryset.update(archived = True)

@admin.action(description="Unarchive products")
def mark_unarchived(modeladmin: admin.ModelAdmin,request: HttpRequest, queryset:QuerySet):
    queryset.update(archived = False)

@admin.register(Product) #Регистрация модели 1
class ProductAdmin(admin.ModelAdmin, ExportAsCSVMixin):
    actions = [
        mark_archived,
        mark_unarchived,
        "export_csv",
    ]

    inlines = [
        OrderInLine,
        ProductInLine,
    ]
    list_display = "pk", "name", "description_short", "price", "discount", "archived"
    list_display_links = "pk", "name",
    ordering =  "name", "pk"
    search_fields = "name", "description", "price"
    fieldsets = [
        (None,{
            "fields": ("name", "description"),
        }),
        ("Price options", {
            "fields": ("price", "discount"),
            "classes": ("wide", "collapse",),
        }),
        ("Images", {
            "fields": ("preview",),
        }),
        ("Extra options", {
            "fields": ("archived",),
            "classes": ("collapse",),
            "description": "Extra options. Field 'archived is for soft delete",
        }),
    ]

    def description_short(self, obj: Product):
        if len(obj.description)<48:
            return obj.description
        return obj.description[:48] + "..."



class ProductInLine(admin.StackedInline):
    model = Order.products.through

@admin.register(Order) #Регистрация модели
class OrderAdmin(admin.ModelAdmin):
    list_display = "delivery_address", "promocode", "created_at", "user_verbose"
    inlines = [
        ProductInLine
    ]
    def get_queryset(self, request):
        return Order.objects.select_related("user").prefetch_related("products")

    def user_verbose(self, obj:Order):
        return obj.user.first_name or obj.username
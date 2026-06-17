from csv import DictReader
from io import TextIOWrapper

from django.contrib import admin
from django.contrib.auth.models import User
from django.db.models import QuerySet
from django.http import HttpRequest
from django.shortcuts import render, redirect
from django.urls import path

from .common import save_csv_products
from .forms import CSVImportForm, OrderCSVImportForm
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
    change_list_template = "shopapp/products_changelist.html"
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

    def import_csv(self, request):
        if request.method =="GET":
            form = CSVImportForm()
            context = {
                "form": form,
            }
            return render(request, "admin/csv_form.html", context)
        form = CSVImportForm(request.POST, request.FILES)
        if not form.is_valid():
            context = {
                "form": form,
            }
            return render(request, "admin/csv_form.html", context, status=400)

        save_csv_products(
            file = form.files["csv_file"].file,
            encoding=request.encoding,
        )
        self.message_user(request, "Data from CSV was imp")
        return redirect("..")


    def get_urls(self):
        urls = super().get_urls()
        new_urls = [
            path(
                "import-products-csv/",
                self.import_csv,
                name="import_products_csv",
            ),
        ]
        return new_urls + urls


class ProductInLine(admin.StackedInline):
    model = Order.products.through




@admin.register(Order) #Регистрация модели
class OrderAdmin(admin.ModelAdmin):
    change_list_template = "shopapp/orders_changelist.html"
    list_display = "delivery_address", "promocode", "created_at", "user_verbose"
    inlines = [
        ProductInLine
    ]
    def get_queryset(self, request):
        return Order.objects.select_related("user").prefetch_related("products")

    def user_verbose(self, obj:Order):
        return obj.user.username if obj.user else "Нет пользователя"

    def import_csv(self, request):
        if request.method == "GET":
            return render(request, "admin/orders_csv_form.html", {"form": OrderCSVImportForm()})

        form = OrderCSVImportForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = TextIOWrapper(form.files["csv_file"].file, encoding="utf-8")
            for row in DictReader(csv_file):
                if not User.objects.filter(id=row["user_id"]).exists():
                    continue

                order = Order.objects.create(
                    delivery_address=row["delivery_address"],
                    promocode=row["promocode"],
                    user_id=row["user_id"],
                )

                product_ids = row["product_ids"].split(",")
                product_ids = [p_id.strip() for p_id in product_ids if p_id.strip()]

                existing_products = Product.objects.filter(id__in=product_ids)
                order.products.add(*existing_products)

            self.message_user(request, "Заказы успешно импортированы!")
            return redirect("..")

    def get_urls(self):
        urls = super().get_urls()
        new_urls = [
            path("import-orders-csv/", self.import_csv, name="import_orders_csv"),
        ]
        return new_urls + urls
"""
В этом модуле лежат различные наборы представлений.

Разные view для интернет-магазина
"""
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.http import HttpResponse, HttpRequest, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, redirect, reverse, get_object_or_404
from timeit import default_timer
from django.contrib.auth.models import Group
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.viewsets import ModelViewSet

from shopapp.forms import ProductForms, OrderForms
from shopapp.models import Product, Order, ProductImage
from .forms import GroupForm
from .serializers import ProductSerializer, OrderSerializer


@extend_schema(description="Product views CRUD")
class ProductViewSet(ModelViewSet):
    """
    Набор представлений для действий над Product
    Полный CRUD для сущностей товара
    """


    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [
        SearchFilter,
        DjangoFilterBackend,
        OrderingFilter,
    ]
    search_fields = ["name", "description"]
    filterset_fields = [
        "name",
        "description",
        "created_at",
        "archived",
    ]
    ordering_fields = [
        "name",
        "description",
        "created_at",
    ]

    @extend_schema(
        summary="Get one product by ID",
        description="Retrieves **product**, return 404 if not found",
        responses={
            200: ProductSerializer,
            404: OpenApiResponse(description="Empty response, product by id not found"),
        }
    )
    def retrieve(self, *args, **kwargs):
        return super().retrieve(*args, *kwargs)

class OrderViewSet(ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    filter_backends = [
        SearchFilter,
        DjangoFilterBackend,
        OrderingFilter,
    ]
    search_fields = ["name", "description"]
    filterset_fields = [
        "delivery_address",
        "created_at",
    ]
    ordering_fields = [
        "delivery_address",
        "promocode",
        "created_at",
    ]



class ShopIndexView(View):
    def get(self, request):
        products = [
            ('Laptop', 1999),
            ('Desktop', 2999),
            ('Smartphone', 999)
        ]
        context = {
            "time_running": default_timer(),
            "products": products,
            "items": 4,
        }
        return render(request, 'shopapp/shop-index.html', context=context)


class GroupsListView(View):
    def get(self, request):
        context = {
            "form": GroupForm(),
            "groups": Group.objects.prefetch_related('permissions').all(),
        }
        return render(request, 'shopapp/groups-list.html', context=context)
    def post(self, request):
        form = GroupForm(request.POST)
        if form.is_valid():
            form.save()
        return redirect(request.path)



class ProductDetailsView(DetailView):
    template_name = "shopapp/product-details.html"
    #model = Product
    queryset = Product.objects.prefetch_related("images")
    context_object_name = "product"

class ProductListView(ListView):
    template_name = 'shopapp/products-list.html'
    #model = Product
    queryset = Product.objects.filter(archived=False)
    context_object_name = "products"

class ProductCreateView(PermissionRequiredMixin, UserPassesTestMixin,CreateView):
    def test_func(self):
        return self.request.user.is_superuser

    permission_required = "shopapp.add_product"
    model = Product
    fields = "name", "price", "description", "discount", "preview"
    success_url = reverse_lazy("shopapp:products_list")
    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)



class ProductUpdateView(UserPassesTestMixin, UpdateView):
    model = Product
    #fields = "name", "price", "description", "discount", "preview"
    template_name_suffix = "_update_form"
    form_class = ProductForms


    def test_func(self):
        user = self.request.user
        if user.is_superuser:
            return True

        product = self.get_object()
        has_perm = user.has_perm("shopapp.change_product")
        is_author = product.created_by == user
        return has_perm and is_author

    def get_success_url(self):
        return reverse(
            "shopapp:product_details",
            kwargs={"pk":self.object.pk},
        )

    def form_valid(self, form):
        response = super().form_valid(form)
        for image in self.request.FILES.getlist("images"):
            ProductImage.objects.create(
                product=self.object,
                image=image,
            )
        return response

class ProductDeleteView(DeleteView):
    model = Product
    success_url = reverse_lazy('shopapp:products_list')

    def form_valid(self, form):
        success_url = self.get_success_url()
        self.object.archived = True
        self.object.save()
        return HttpResponseRedirect(success_url)


class OrderCreateView(CreateView):
    model = Order
    fields = "user","products",
    success_url = reverse_lazy("shopapp:orders_list")

class OrdersListView(LoginRequiredMixin,ListView):
    template_name = 'shopapp/orders_list.html'
    context_object_name = "order"
    queryset = (
        Order.objects
        .select_related("user")
        .prefetch_related("products")
    )

class OrderDetailView(PermissionRequiredMixin, DetailView):
    permission_required = "shopapp.view_order"
    queryset = (
        Order.objects
        .select_related("user")
        .prefetch_related("products")
    )

class OrderUpdateView(UpdateView):
    model = Order
    fields = "user", "products",
    template_name_suffix = "_update_form"

    def get_success_url(self):
        return reverse(
            "shopapp:order_details",
            kwargs={"pk":self.object.pk},
        )


class OrderDeleteView(DeleteView):
    model = Order
    success_url = reverse_lazy('shopapp:orders_list')


@user_passes_test(lambda u: u.is_staff)
def orders_export_view(request):
    orders = Order.objects.prefetch_related("products").all()

    orders_list = []
    for order in orders:
        orders_list.append({
            "id": order.pk,
            "delivery_address": order.delivery_address,
            "promocode": order.promocode,
            "user": order.user_id,  # ID пользователя
            "products": list(order.products.values_list("id", flat=True)),
        })
    return JsonResponse({"orders": orders_list})
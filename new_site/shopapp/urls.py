from django.urls import path, include
from django.views.decorators.cache import cache_page
from rest_framework.routers import DefaultRouter

from .views import (OrdersListView,
                    OrderCreateView,
                    OrderUpdateView,
                    OrderDeleteView,
                    ShopIndexView,
                    GroupsListView,
                    ProductDetailsView,
                    ProductListView,
                    OrderDetailView,
                    ProductCreateView,
                    ProductUpdateView,
                    ProductDeleteView,
                    orders_export_view,
                    ProductViewSet,
                    OrderViewSet, LatestProductsFeed, UserOrdersListView, UserOrdersExportView,
                    )

app_name = 'shopapp'

routers = DefaultRouter()
routers.register("products", ProductViewSet)
routers.register("orders", OrderViewSet)

urlpatterns = [
    path("", ShopIndexView.as_view(), name = "index"),
    path("api/",  include(routers.urls)),
    path("groups/", GroupsListView.as_view(), name="groups_list"),
    path("products/", ProductListView.as_view(), name="products_list"),
    path("products/create/", ProductCreateView.as_view(), name="product_create"),
    path("products/<int:pk>/", ProductDetailsView.as_view(), name="product_details"),
    path("products/<int:pk>/update/", ProductUpdateView.as_view(), name="product_update"),
    path("products/<int:pk>/archive/", ProductDeleteView.as_view(), name="product_delete"),
    path("orders/", OrdersListView.as_view(), name="orders_list"),
    path("orders/create", OrderCreateView.as_view(), name="order_create"),
    path("orders/<int:pk>/", OrderDetailView.as_view(), name="order_details"),
    path("orders/<int:pk>/update", OrderUpdateView.as_view(), name="order_update"),
    path("orders/<int:pk>/archive/", OrderDeleteView.as_view(), name="order_delete"),
    path("orders/export/", orders_export_view, name="order_export"),
    path("products/latest/feed/", LatestProductsFeed(), name="products_feed"),
    path("users/<int:user_id>/orders/",UserOrdersListView.as_view(),name="user_orders_list"),
    path("users/<int:user_id>/orders/export/",UserOrdersExportView.as_view(),name="user_orders_export"),

]


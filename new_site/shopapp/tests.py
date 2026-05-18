from http.client import responses
from os.path import exists
from string import ascii_letters
from random import choices

from django.conf import settings
from django.contrib.auth.models import User, Permission
from django.contrib.contenttypes.models import ContentType
from django.template.defaultfilters import first

from django.test import TestCase
from django.urls import reverse

from shopapp.models import Product, Order
from shopapp.utils import add_two_numbers
#
# class AddTwoNumbersTestCase(TestCase):
#     def test_add_two_numbers(self):
#         result = add_two_numbers(2, 3)
#         self.assertEqual(result, 5)


# class ProductCreateViewTestCase(TestCase):
#     def setUp(self):
#         self.user = User.objects.create_superuser(
#             username="testuser",
#             password="password",
#             email="test@test.com"
#         )
#         self.client.force_login(self.user)
#
#         self.product_name = "".join(choices(ascii_letters, k=10))
#         Product.objects.filter(name=self.product_name).delete()
#
#     def test_create_product(self):
#         response = self.client.post(
#             reverse("shopapp:product_create"),
#             {
#                 "name": self.product_name,
#                 "price": "67",
#                 "description": "A good table",
#                 "discount": "10"
#             },
#         )
#         self.assertRedirects(response, reverse("shopapp:products_list"))
#         self.assertTrue(
#             Product.objects.filter(name=self.product_name).exists()
#         )


class ProductDetailsViewTestCase(TestCase):

    @classmethod
    def setUpClass(cls):
        cls.user = User.objects.create_user(username="testuser")
        cls.product = Product.objects.create(
            name="Best product",
            created_by=cls.user,
        )
    @classmethod
    def tearDownClass(cls):
        cls.product.delete()

    def test_get_product(self):
        response = self.client.get(
            reverse("shopapp:product_details", kwargs={"pk": self.product.pk})
        )
        self.assertEqual(response.status_code, 200)


    def test_get_product_and_content(self):
        response = self.client.get(
            reverse("shopapp:product_details", kwargs={"pk": self.product.pk})
        )
        self.assertContains(response, self.product.name)

# class ProductsListViewTestCase(TestCase):
#     fixtures = [
#         'products-fixtures.json',
#     ]
#     def test_products(self):
#         response = self.client.get(reverse("shopapp:products_list"))
#         self.assertQuerySetEqual(
#             qs=Product.objects.filter(archived=False).all(),
#             values=(p.pk for p in response.context["products"]),
#             transform=lambda p: p.pk,
#         )
#         self.assertTemplateUsed(response, 'shopapp/products-list.html')

class OrdersListViewTestCase(TestCase):

    @classmethod
    def setUpClass(cls):
        cls.user = User.objects.create_user(username="bob_test", password="qwerty")

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()

    def setUp(self):
        self.client.force_login(self.user)

    def test_orders_view(self):
        response = self.client.get(reverse("shopapp:orders_list"))
        self.assertContains(response, "Orders")

    def test_orders_view_not_authenticated(self):
        self.client.logout()
        response = self.client.get(reverse("shopapp:orders_list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(str(settings.LOGIN_URL), response.url)



class OrderDetailViewTestCase(TestCase):

    @classmethod
    def setUpClass(cls):
        cls.user = User.objects.create_user(username="bob_test", password="qwerty")
        view_order_perm = Permission.objects.get(codename="view_order")
        cls.user.user_permissions.add(view_order_perm)

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()

    def setUp(self):
        self.client.force_login(self.user)
        self.order = Order.objects.create(
            user=self.user,
            delivery_address="??.???????, ?.67",
            promocode="PROMO2026"
        )

    def tearDown(self):
        self.order.delete()

    def test_order_details(self):
        response = self.client.get(
            reverse("shopapp:order_details", kwargs={"pk": self.order.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.order.delivery_address)
        self.assertContains(response, self.order.promocode)
        self.assertEqual(response.context["order"].pk, self.order.pk)


class OrdersExportTestCase(TestCase):
    fixtures = [
        "users.json",
        "products.json",
        "orders.json",
    ]

    @classmethod
    def setUpClass(cls):
        cls.user = User.objects.create_user(
            username="bob_test",
            password="qwerty",
            is_staff=True
        )

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()

    def setUp(self):
        self.client.force_login(self.user)
        if not Order.objects.exists():
            product = Product.objects.first()
            order = Order.objects.create(
                user=self.user,
                delivery_address="??. ??????????, ?. 1",
                promocode="EXPORT100"
            )
            if product:
                order.products.add(product)

    def test_orders_export_json(self):
        response = self.client.get(
            reverse("shopapp:order_export")
        )
        self.assertEqual(response.status_code, 200)

        data = response.json()
        self.assertIn("orders", data)

        first_order = data["orders"][0]

        self.assertIn("id", first_order)
        self.assertIn("delivery_address", first_order)
        self.assertIn("promocode", first_order)
        self.assertIn("user", first_order)
        self.assertIn("products", first_order)

        self.assertIsInstance(first_order["products"], list)
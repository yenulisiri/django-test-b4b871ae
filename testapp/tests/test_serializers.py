from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Address, UserProfile, VendorProfile, Product, ShoppingCart, CartItem, Order, OrderItem, Payment, Review
from testapp.serializers import AddressSerializer, UserProfileSerializer, VendorProfileSerializer, ProductSerializer, ShoppingCartSerializer, CartItemSerializer, OrderSerializer, OrderItemSerializer, PaymentSerializer, ReviewSerializer, UserSerializer
from decimal import Decimal
import uuid
class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

        self.address_data = {
            'street': '123 Test St',
            'city': 'Testville',
            'state': 'TS',
            'zip_code': '12345',
            'country': 'USA'
        }

        self.user_profile_data = {
            'user': self.user.id,
            'role': 'Customer'
        }

        self.vendor_profile_data = {
            'user_profile': None,
            'vendor_name': 'Test Vendor'
        }

        self.product_data = {
            'vendor': None,
            'name': 'Test Product',
            'description': 'Test description',
            'price': 10.00,
            'stock_level': 100,
            'images': 'http://example.com/image.jpg'
        }

        self.shopping_cart_data = {
            'user': self.user.id,
            'discount_code': 'TEST10'
        }

        self.order_data = {
            'user': self.user.id,
            'total_amount': 100.00,
            'status': 'Pending',
            'shipping_address': None,
            'billing_address': None
        }

        self.payment_data = {
            'amount': 100.00,
            'status': 'Pending',
            'transaction_id': '12345',
            'gateway': 'Test Gateway'
        }

        self.review_data = {
            'product': None,
            'user': self.user.id,
            'rating': 5,
            'comment': 'Great product!',
            'status': 'Pending'
        }

    def test_address_serializer_valid_data(self):
        serializer = AddressSerializer(data=self.address_data)
        self.assertTrue(serializer.is_valid())
        address = serializer.save()
        self.assertEqual(address.street, self.address_data['street'])

    def test_address_serializer_invalid_data(self):
        invalid_data = {'zip_code': 'invalid'}
        serializer = AddressSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())

    def test_user_serializer_valid_data(self):
        user_data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'strongpass',
            'first_name': 'First',
            'last_name': 'Last'
        }
        serializer = UserSerializer(data=user_data)
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        self.assertEqual(user.username, user_data['username'])
        self.assertTrue(user.check_password(user_data['password']))

    def test_user_serializer_invalid_data(self):
        invalid_data = {'username': 'newuser', 'email': 'invalid', 'password': 'pass'}
        serializer = UserSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)
        self.assertIn('password', serializer.errors)
        self.assertEqual(len(serializer.errors), 2)

    def test_user_profile_serializer_valid_data(self):
        serializer = UserProfileSerializer(data={'user': self.user.id, 'role':'Customer'})
        self.assertTrue(serializer.is_valid())
        serializer.save(user=self.user)
        self.assertEqual(UserProfile.objects.count(), 1)

    def test_vendor_profile_serializer_valid_data(self):
         user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
         data = {'user_profile': user_profile.pk, 'vendor_name': 'Test Vendor'}
         serializer = VendorProfileSerializer(data=data)
         self.assertTrue(serializer.is_valid())
         serializer.save(user_profile=user_profile)
         self.assertEqual(VendorProfile.objects.count(), 1)

    def test_product_serializer_valid_data(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        data = {'vendor': vendor_profile.pk, 'name': 'Test Product', 'description': 'Test Description', 'price': 10.00, 'stock_level': 100}
        serializer = ProductSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        serializer.save(vendor=vendor_profile)
        self.assertEqual(Product.objects.count(), 1)
        
    def test_product_serializer_invalid_data(self):
        invalid_data = {'vendor': 1, 'name': 'Test Product', 'description': 'Test Description', 'price': -10.00, 'stock_level': 100}
        serializer = ProductSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('price', serializer.errors)
        self.assertEqual(len(serializer.errors), 1)

    def test_shopping_cart_serializer_valid_data(self):
        serializer = ShoppingCartSerializer(data={'user': self.user.id, 'discount_code': 'TEST10'})
        self.assertTrue(serializer.is_valid())
        serializer.save(user=self.user)
        self.assertEqual(ShoppingCart.objects.count(), 1)

    def test_cart_item_serializer_valid_data(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        product = Product.objects.create(vendor=vendor_profile, name="Test Product", description="Test Description", price=10.00, stock_level=100)
        shopping_cart = ShoppingCart.objects.create(user=self.user)
        data = {'cart':shopping_cart.pk, 'product': product.pk, 'quantity': 2, 'unit_price': 10.00}
        serializer = CartItemSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        serializer.save(cart=shopping_cart, unit_price=product.price)
        self.assertEqual(CartItem.objects.count(), 1)

    def test_order_serializer_valid_data(self):
        address = Address.objects.create(street="123 Main St",city="Anytown",state="CA",zip_code="91234",country="USA")
        shipping_address_id = address.pk
        billing_address_id = address.pk
        data = {'user': self.user.id, 'total_amount': 100.00, 'status': 'Pending', 'shipping_address': shipping_address_id, 'billing_address': billing_address_id}
        serializer = OrderSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        serializer.save(user=self.user,shipping_address=address, billing_address=address)
        self.assertEqual(Order.objects.count(), 1)

    def test_order_item_serializer_valid_data(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        product = Product.objects.create(vendor=vendor_profile, name="Test Product", description="Test Description", price=10.00, stock_level=100)
        address = Address.objects.create(street="123 Main St",city="Anytown",state="CA",zip_code="91234",country="USA")
        order = Order.objects.create(user=self.user, total_amount=100.00, shipping_address=address, billing_address=address)
        data = {'order': order.pk, 'product': product.pk, 'quantity': 2, 'price_at_purchase': 10.00}
        serializer = OrderItemSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        serializer.save(order=order)
        self.assertEqual(OrderItem.objects.count(), 1)

    def test_payment_serializer_valid_data(self):
        data = {'amount': 100.00, 'status': 'Pending', 'transaction_id': '12345', 'gateway': 'Test Gateway'}
        serializer = PaymentSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        serializer.save()
        self.assertEqual(Payment.objects.count(), 1)

    def test_review_serializer_valid_data(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        product = Product.objects.create(vendor=vendor_profile, name="Test Product", description="Test Description", price=10.00, stock_level=100)
        data = {'product': product.pk, 'user': self.user.id, 'rating': 5, 'comment': 'Great product!', 'status': 'Pending'}
        serializer = ReviewSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        serializer.save(user=self.user)
        self.assertEqual(Review.objects.count(), 1)
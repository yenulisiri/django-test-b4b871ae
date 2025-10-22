from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Address, UserProfile, VendorProfile, Product, ShoppingCart, CartItem, Order, OrderItem, Payment, Review
import uuid

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_address_creation(self):
        address = Address.objects.create(
            street="123 Main St",
            city="Anytown",
            state="CA",
            zip_code="91234",
            country="USA"
        )
        self.assertEqual(str(address), "123 Main St, Anytown, CA")

    def test_user_profile_creation(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        self.assertEqual(str(user_profile), "testuser")

    def test_vendor_profile_creation(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        self.assertEqual(str(vendor_profile), "Test Vendor")

    def test_product_creation(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        product = Product.objects.create(vendor=vendor_profile, name="Test Product", description="Test Description", price=10.00, stock_level=100)
        self.assertEqual(str(product), "Test Product")

    def test_shopping_cart_creation(self):
        shopping_cart = ShoppingCart.objects.create(user=self.user)
        self.assertEqual(str(shopping_cart), "Cart for testuser")

    def test_cart_item_creation(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        product = Product.objects.create(vendor=vendor_profile, name="Test Product", description="Test Description", price=10.00, stock_level=100)
        shopping_cart = ShoppingCart.objects.create(user=self.user)
        cart_item = CartItem.objects.create(cart=shopping_cart, product=product, quantity=2, unit_price=10.00)
        self.assertIn("Test Product", str(cart_item))
        self.assertIn(str(shopping_cart.cart_id), str(cart_item))

    def test_order_creation(self):
        address = Address.objects.create(
            street="123 Main St",
            city="Anytown",
            state="CA",
            zip_code="91234",
            country="USA"
        )
        order = Order.objects.create(user=self.user, total_amount=100.00, shipping_address=address, billing_address=address)
        self.assertIn(self.user.username, str(order))

    def test_order_item_creation(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        product = Product.objects.create(vendor=vendor_profile, name="Test Product", description="Test Description", price=10.00, stock_level=100)
        address = Address.objects.create(
            street="123 Main St",
            city="Anytown",
            state="CA",
            zip_code="91234",
            country="USA"
        )
        order = Order.objects.create(user=self.user, total_amount=100.00, shipping_address=address, billing_address=address)
        order_item = OrderItem.objects.create(order=order, product=product, quantity=2, price_at_purchase=10.00)
        self.assertIn("Test Product", str(order_item))
        self.assertIn(str(order.order_id), str(order_item))

    def test_payment_creation(self):
        payment = Payment.objects.create(amount=100.00, gateway="Test Gateway")
        self.assertIn("Pending", str(payment))

    def test_review_creation(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        product = Product.objects.create(vendor=vendor_profile, name="Test Product", description="Test Description", price=10.00, stock_level=100)
        review = Review.objects.create(product=product, user=self.user, rating=5, comment="Great product!")
        self.assertIn(self.user.username, str(review))
        self.assertIn("Test Product", str(review))

    def test_product_update_stock(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        product = Product.objects.create(vendor=vendor_profile, name="Test Product", description="Test Description", price=10.00, stock_level=100)
        product.update_stock(50)
        self.assertEqual(product.stock_level, 150)

    def test_shopping_cart_calculate_total(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        product = Product.objects.create(vendor=vendor_profile, name="Test Product", description="Test Description", price=10.00, stock_level=100)
        shopping_cart = ShoppingCart.objects.create(user=self.user)
        CartItem.objects.create(cart=shopping_cart, product=product, quantity=2, unit_price=10.00)
        total = shopping_cart.calculate_total()
        self.assertEqual(total, 20.00)

    def test_order_update_status(self):
        address = Address.objects.create(
            street="123 Main St",
            city="Anytown",
            state="CA",
            zip_code="91234",
            country="USA"
        )
        order = Order.objects.create(user=self.user, total_amount=100.00, shipping_address=address, billing_address=address)
        order.update_status('Shipped')
        self.assertEqual(order.status, 'Shipped')

    def test_rating_range_validation(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        product = Product.objects.create(vendor=vendor_profile, name="Test Product", description="Test Description", price=10.00, stock_level=100)
        with self.assertRaises(ValidationError):
            Review.objects.create(product=product, user=self.user, rating=0, comment="Bad product")

        with self.assertRaises(ValidationError):
            Review.objects.create(product=product, user=self.user, rating=6, comment="Bad product")
    def test_vendor_id_is_uuid(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        try:
            uuid.UUID(str(vendor_profile.vendor_id))
        except ValueError:
            self.fail("vendor_id is not a valid UUID")

    def test_product_id_is_uuid(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        product = Product.objects.create(vendor=vendor_profile, name="Test Product", description="Test Description", price=10.00, stock_level=100)
        try:
            uuid.UUID(str(product.product_id))
        except ValueError:
            self.fail("product_id is not a valid UUID")

    def test_cart_id_is_uuid(self):
        shopping_cart = ShoppingCart.objects.create(user=self.user)
        try:
            uuid.UUID(str(shopping_cart.cart_id))
        except ValueError:
            self.fail("cart_id is not a valid UUID")
    
    def test_order_id_is_uuid(self):
        address = Address.objects.create(
            street="123 Main St",
            city="Anytown",
            state="CA",
            zip_code="91234",
            country="USA"
        )
        order = Order.objects.create(user=self.user, total_amount=100.00, shipping_address=address, billing_address=address)
        try:
            uuid.UUID(str(order.order_id))
        except ValueError:
            self.fail("order_id is not a valid UUID")
    
    def test_payment_id_is_uuid(self):
         payment = Payment.objects.create(amount=100.00, gateway="Test Gateway")
         try:
             uuid.UUID(str(payment.payment_id))
         except ValueError:
             self.fail("payment_id is not a valid UUID")

    def test_review_id_is_uuid(self):
        user_profile = UserProfile.objects.create(user=self.user, role='Vendor')
        vendor_profile = VendorProfile.objects.create(user_profile=user_profile, vendor_name="Test Vendor")
        product = Product.objects.create(vendor=vendor_profile, name="Test Product", description="Test Description", price=10.00, stock_level=100)
        review = Review.objects.create(product=product, user=self.user, rating=5, comment="Great product!")
        try:
            uuid.UUID(str(review.review_id))
        except ValueError:
            self.fail("review_id is not a valid UUID")
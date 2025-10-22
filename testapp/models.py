from django.db import models
from django.contrib.auth.models import User
import uuid
from django.core.validators import MinValueValidator, MaxValueValidator


class Address(models.Model):
    street = models.CharField(max_length=255)
    city = models.CharField(max_length=255)
    state = models.CharField(max_length=255)
    zip_code = models.CharField(max_length=10)
    country = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.street}, {self.city}, {self.state}"

class UserProfile(models.Model):
    USER_ROLES = (
        ('Customer', 'Customer'),
        ('Vendor', 'Vendor'),
        ('Admin', 'Admin'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='user_profile')
    role = models.CharField(max_length=10, choices=USER_ROLES, default='Customer')

    def __str__(self):
        return self.user.username

class VendorProfile(models.Model):
    vendor_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_profile = models.OneToOneField(UserProfile, on_delete=models.CASCADE, related_name='vendor_profile')
    vendor_name = models.CharField(max_length=255)

    def __str__(self):
        return self.vendor_name


class Product(models.Model):
    product_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vendor = models.ForeignKey(VendorProfile, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_level = models.IntegerField(default=0)
    images = models.CharField(max_length=255, blank=True, null=True) # Storing image URLs

    def update_stock(self, quantity):
        self.stock_level += quantity
        self.save()

    def __str__(self):
        return self.name


class ShoppingCart(models.Model):
    cart_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='shopping_cart')
    discount_code = models.CharField(max_length=50, blank=True, null=True)

    def calculate_total(self):
        total = sum(item.quantity * item.unit_price for item in self.items.all())
        return total

    def __str__(self):
        return f"Cart for {self.user.username}"


class CartItem(models.Model):
    cart = models.ForeignKey(ShoppingCart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.IntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)  # Price at the time of adding to cart

    def __str__(self):
        return f"{self.quantity} x {self.product.name} in Cart {self.cart.cart_id}"


class Order(models.Model):
    ORDER_STATUSES = (
        ('Pending', 'Pending'),
        ('Processing', 'Processing'),
        ('Shipped', 'Shipped'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    )

    order_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    order_date = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=ORDER_STATUSES, default='Pending')
    shipping_address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, related_name='shipping_orders')
    billing_address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, related_name='billing_orders')
    payment = models.ForeignKey('Payment', on_delete=models.SET_NULL, null=True, related_name='order_payment')

    def update_status(self, new_status):
        self.status = new_status
        self.save()

    def __str__(self):
        return f"Order {self.order_id} by {self.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='order_items')
    quantity = models.IntegerField()
    price_at_purchase = models.DecimalField(max_digits=10, decimal_places=2)  # Price at the time of order

    def __str__(self):
        return f"{self.quantity} x {self.product.name} in Order {self.order.order_id}"


class Payment(models.Model):
    PAYMENT_STATUSES = (
        ('Pending', 'Pending'),
        ('Completed', 'Completed'),
        ('Failed', 'Failed'),
    )

    payment_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUSES, default='Pending')
    transaction_id = models.CharField(max_length=255, blank=True, null=True)
    gateway = models.CharField(max_length=255)
    payment_date = models.DateTimeField(auto_now_add=True)

    def process(self):
        pass

    def __str__(self):
        return f"Payment {self.payment_id} - {self.status}"


class Review(models.Model):
    REVIEW_STATUSES = (
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    )

    review_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    review_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=REVIEW_STATUSES, default='Pending')

    def submit(self):
        pass

    def moderate(self):
        pass

    def __str__(self):
        return f"Review by {self.user.username} for {self.product.name}"
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Address, UserProfile, VendorProfile, Product, ShoppingCart, CartItem, Order, OrderItem, Payment, Review
from .serializers import AddressSerializer, UserProfileSerializer, VendorProfileSerializer, ProductSerializer, ShoppingCartSerializer, CartItemSerializer, OrderSerializer, OrderItemSerializer, PaymentSerializer, ReviewSerializer, UserSerializer
from django.contrib.auth.models import User
from rest_framework import generics
from rest_framework import permissions
from rest_framework.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from rest_framework import filters
from rest_framework import pagination
from rest_framework import throttling

class CustomPagination(pagination.PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

class ProductListRateThrottle(throttling.UserRateThrottle):
    rate = '20/min'

class ProductDetailRateThrottle(throttling.UserRateThrottle):
    rate = '10/min'

class AddressListCreateAPIView(generics.ListCreateAPIView):
    queryset = Address.objects.all()
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class AddressRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Address.objects.all()
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class UserCreateAPIView(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

class UserProfileListCreateAPIView(generics.ListCreateAPIView):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class UserProfileRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.user_profile

class VendorProfileListCreateAPIView(generics.ListCreateAPIView):
    queryset = VendorProfile.objects.all()
    serializer_class = VendorProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

class VendorProfileRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = VendorProfile.objects.all()
    serializer_class = VendorProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        vendor_id = self.kwargs['pk']
        vendor = get_object_or_404(VendorProfile, vendor_id=vendor_id)
        user_profile = vendor.user_profile
        if user_profile.user != self.request.user and self.request.user.user_profile.role != 'Admin':
            raise PermissionDenied("You do not have permission to access this vendor's profile.")
        return vendor

class ProductListCreateAPIView(generics.ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['price', 'stock_level']
    pagination_class = CustomPagination
    throttle_classes = [ProductListRateThrottle]

    def perform_create(self, serializer):
        user_profile = self.request.user.user_profile
        if user_profile.role != 'Vendor':
            raise PermissionDenied("Only vendors can create products.")
        vendor_profile = user_profile.vendor_profile
        serializer.save(vendor=vendor_profile)

class ProductRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    throttle_classes = [ProductDetailRateThrottle]

    def get_object(self):
        product_id = self.kwargs['pk']
        product = get_object_or_404(Product, product_id=product_id)

        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            user_profile = self.request.user.user_profile
            if user_profile.role != 'Vendor':
                raise PermissionDenied("Only vendors can edit/delete products.")
            if product.vendor.user_profile != user_profile:
                raise PermissionDenied("You do not have permission to edit/delete this product.")
        return product

class ShoppingCartRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = ShoppingCartSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        cart, created = ShoppingCart.objects.get_or_create(user=self.request.user)
        return cart

    def perform_update(self, serializer):
        serializer.save(user=self.request.user)

class CartItemCreateAPIView(generics.CreateAPIView):
    queryset = CartItem.objects.all()
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        cart, created = ShoppingCart.objects.get_or_create(user=self.request.user)
        product = serializer.validated_data['product']
        quantity = serializer.validated_data['quantity']
        unit_price = product.price

        serializer.save(cart=cart, unit_price=unit_price)

class CartItemDestroyAPIView(generics.DestroyAPIView):
    queryset = CartItem.objects.all()
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        cart = ShoppingCart.objects.get(user=self.request.user)
        product_id = self.kwargs['pk']
        cart_item = get_object_or_404(CartItem, cart=cart, product_id=product_id)
        return cart_item

class CartItemUpdateAPIView(generics.UpdateAPIView):
        queryset = CartItem.objects.all()
        serializer_class = CartItemSerializer
        permission_classes = [permissions.IsAuthenticated]

        def get_object(self):
            cart = ShoppingCart.objects.get(user=self.request.user)
            product_id = self.kwargs['pk']
            cart_item = get_object_or_404(CartItem, cart=cart, product_id=product_id)
            return cart_item

class OrderListCreateAPIView(generics.ListCreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.user_profile.role == 'Admin':
            return Order.objects.all()
        return Order.objects.filter(user=user)

    def perform_create(self, serializer):
        cart = ShoppingCart.objects.get(user=self.request.user)
        total_amount = cart.calculate_total()

        shipping_address_data = self.request.data.get('shipping_address')
        billing_address_data = self.request.data.get('billing_address')

        shipping_address = Address.objects.get(pk=shipping_address_data)
        billing_address = Address.objects.get(pk=billing_address_data)

        order = serializer.save(user=self.request.user, total_amount=total_amount, shipping_address = shipping_address, billing_address=billing_address)

        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price_at_purchase=cart_item.unit_price
            )
        cart.items.all().delete()

class OrderRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        order_id = self.kwargs['pk']
        order = get_object_or_404(Order, order_id=order_id)
        user = self.request.user

        if user.user_profile.role != 'Admin' and order.user != user:
            raise PermissionDenied("You do not have permission to access this order.")
        return order

    def perform_update(self, serializer):
        user = self.request.user
        if user.user_profile.role != 'Admin':
            raise PermissionDenied("Only admins can update order status.")
        serializer.save()

class PaymentCreateAPIView(generics.CreateAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

class ReviewListCreateAPIView(generics.ListCreateAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class ReviewRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_object(self):
        review_id = self.kwargs['pk']
        review = get_object_or_404(Review, review_id=review_id)

        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            user = self.request.user
            if user.user_profile.role != 'Admin' and review.user != user:
                raise PermissionDenied("You do not have permission to modify/delete this review.")
        return review
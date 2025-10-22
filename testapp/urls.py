from django.urls import path
from . import views
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('addresses/', views.AddressListCreateAPIView.as_view(), name='address-list-create'),
    path('addresses/<uuid:pk>/', views.AddressRetrieveUpdateDestroyAPIView.as_view(), name='address-retrieve-update-destroy'),

    path('users/', views.UserCreateAPIView.as_view(), name='user-create'),
    path('userprofiles/', views.UserProfileListCreateAPIView.as_view(), name='userprofile-list-create'),
    path('userprofiles/me/', views.UserProfileRetrieveUpdateDestroyAPIView.as_view(), name='userprofile-retrieve-update-destroy'),

    path('vendors/', views.VendorProfileListCreateAPIView.as_view(), name='vendor-list-create'),
    path('vendors/<uuid:pk>/', views.VendorProfileRetrieveUpdateDestroyAPIView.as_view(), name='vendor-retrieve-update-destroy'),

    path('products/', views.ProductListCreateAPIView.as_view(), name='product-list-create'),
    path('products/<uuid:pk>/', views.ProductRetrieveUpdateDestroyAPIView.as_view(), name='product-retrieve-update-destroy'),

    path('cart/', views.ShoppingCartRetrieveUpdateAPIView.as_view(), name='cart-retrieve-update'),
    path('cart/items/', views.CartItemCreateAPIView.as_view(), name='cartitem-create'),
    path('cart/items/<uuid:pk>/', views.CartItemDestroyAPIView.as_view(), name='cartitem-destroy'),
    path('cart/items/update/<uuid:pk>/', views.CartItemUpdateAPIView.as_view(), name='cartitem-update'),

    path('orders/', views.OrderListCreateAPIView.as_view(), name='order-list-create'),
    path('orders/<uuid:pk>/', views.OrderRetrieveUpdateAPIView.as_view(), name='order-retrieve-update'),

    path('payments/', views.PaymentCreateAPIView.as_view(), name='payment-create'),

    path('reviews/', views.ReviewListCreateAPIView.as_view(), name='review-list-create'),
    path('reviews/<uuid:pk>/', views.ReviewRetrieveUpdateDestroyAPIView.as_view(), name='review-retrieve-update-destroy'),
]
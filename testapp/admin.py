from django.contrib import admin
from .models import Address, UserProfile, VendorProfile, Product, ShoppingCart, CartItem, Order, OrderItem, Payment, Review

admin.site.register(Address)
admin.site.register(UserProfile)
admin.site.register(VendorProfile)
admin.site.register(Product)
admin.site.register(ShoppingCart)
admin.site.register(CartItem)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Payment)
admin.site.register(Review)
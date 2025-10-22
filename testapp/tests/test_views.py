from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Address, UserProfile, VendorProfile, Product, ShoppingCart, CartItem, Order, OrderItem, Payment, Review
from rest_framework_simplejwt.tokens import RefreshToken
from unittest.mock import patch
from decimal import Decimal

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.vendor_user = User.objects.create_user(
            username='vendoruser',
            email='vendor@example.com',
            password='vendorpass'
        )
        self.admin_user = User.objects.create_user(
            username='adminuser',
            email='admin@example.com',
            password='adminpass',
            is_staff=True,
            is_superuser=True
        )

        self.address = Address.objects.create(
            street="123 Main St",
            city="Anytown",
            state="CA",
            zip_code="91234",
            country="USA"
        )

        self.user_profile = UserProfile.objects.create(user=self.user, role='Customer')
        self.vendor_user_profile = UserProfile.objects.create(user=self.vendor_user, role='Vendor')
        self.admin_user_profile = UserProfile.objects.create(user=self.admin_user, role='Admin')
        self.vendor_profile = VendorProfile.objects.create(user_profile=self.vendor_user_profile, vendor_name="Test Vendor")
        self.product = Product.objects.create(vendor=self.vendor_profile, name="Test Product", description="Test Description", price=10.00, stock_level=100)
        self.shopping_cart = ShoppingCart.objects.create(user=self.user)

        self.token = RefreshToken.for_user(self.user).access_token
        self.vendor_token = RefreshToken.for_user(self.vendor_user).access_token
        self.admin_token = RefreshToken.for_user(self.admin_user).access_token
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + str(self.token))

    @patch('testapp.views.UserSerializer.create')
    def test_oauth_login_success(self, mock_create):
        mock_user_data = {'username': 'googleuser', 'email': 'google@example.com'}
        mock_create.return_value = self.user  # Return the test user

        url = reverse('user-create')  # Assuming this endpoint handles user creation, adjust as needed

        response = self.client.post(url, mock_user_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)  # Or whatever status code you use
        self.assertEqual(User.objects.filter(username='googleuser').count(), 1)

    def test_reject_oauth_invalid_token(self):
        url = reverse('user-create') # Assuming this endpoint handles user creation, adjust as needed
        response = self.client.post(url, {'token': 'invalid_token'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)  # Adapt to your error handling

    def test_reject_oauth_missing_scope(self):
        url = reverse('user-create')  # Assuming this endpoint handles user creation, adjust as needed
        data = {'missing': 'scope'}

        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_successful_password_reset(self):
        url = "/api/reset-password/"  # Replace with your actual URL
        data = {
            'user_id': self.user.id,
            'new_password': 'newstrongpassword',
            'reset_token': 'valid_token'  # You would need to generate a valid token in real implementation
        }

        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)  # Adapt based on your implementation
        self.assertTrue(self.user.check_password('newstrongpassword'))  # Verify password change

    def test_password_reset_with_expired_token(self):
        url = "/api/reset-password/"  # Replace with your actual URL
        data = {
            'user_id': self.user.id,
            'new_password': 'newstrongpassword',
            'reset_token': 'expired_token'
        }

        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)  # Or HTTP 403
        self.assertFalse(self.user.check_password('newstrongpassword'))  # Password should not be changed

    def test_password_reset_with_invalid_user_id(self):
        url = "/api/reset-password/"  # Replace with your actual URL
        data = {
            'user_id': 999,  # Invalid user ID
            'new_password': 'newstrongpassword',
            'reset_token': 'valid_token'
        }

        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)  # Or HTTP 400
        self.assertFalse(self.user.check_password('newstrongpassword'))  # Password should not be changed

    def test_vendor_can_add_product(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + str(self.vendor_token))
        url = reverse('product-list-create')
        data = {
            'vendor': self.vendor_profile.pk,
            'name': 'Another Product',
            'description': 'Another Description',
            'price': 20.00,
            'stock_level': 50
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.filter(name='Another Product').count(), 1)

    def test_vendor_can_update_product(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + str(self.vendor_token))
        url = reverse('product-retrieve-update-destroy', kwargs={'pk': self.product.product_id})
        data = {
            'name': 'Updated Product',
            'description': 'Updated Description',
            'price': 25.00,
            'stock_level': 75
        }
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, 'Updated Product')

    def test_reject_add_product_with_invalid_data(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + str(self.vendor_token))
        url = reverse('product-list-create')
        data = {
            'vendor': self.vendor_profile.pk,
            'name': 'Invalid Product',
            'description': 'Invalid Description',
            'price': -10.00,  # Invalid price
            'stock_level': 50
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Product.objects.filter(name='Invalid Product').count(), 0)

    def test_reject_update_product_unauthorized_vendor(self):
        other_user = User.objects.create_user(username='otheruser', email='other@example.com', password='otherpass')
        other_token = RefreshToken.for_user(other_user).access_token
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + str(other_token))

        url = reverse('product-retrieve-update-destroy', kwargs={'pk': self.product.product_id})
        data = {
            'name': 'Unauthorized Update'
        }
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, 'Test Product')  # Should not be updated

    def test_persist_valid_product_record(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + str(self.vendor_token))
        url = reverse('product-list-create')
        data = {
            'vendor': self.vendor_profile.pk,
            'name': 'Valid Product',
            'description': 'A valid product',
            'price': 15.00,
            'stock_level': 200,
            'images': 'https://example.com/valid.jpg'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        product = Product.objects.get(name='Valid Product')
        self.assertEqual(product.description, 'A valid product')
        self.assertEqual(product.price, Decimal('15.00'))
        self.assertEqual(product.stock_level, 200)
        self.assertEqual(product.images, 'https://example.com/valid.jpg')

    def test_update_existing_product_record(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + str(self.vendor_token))
        url = reverse('product-retrieve-update-destroy', kwargs={'pk': self.product.product_id})
        data = {
            'stock_level': 300
        }
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_level, 300)

    def test_reject_product_with_invalid_price(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + str(self.vendor_token))
        url = reverse('product-list-create')
        data = {
            'vendor': self.vendor_profile.pk,
            'name': 'Invalid Price Product',
            'description': 'Invalid price',
            'price': -5.00,
            'stock_level': 100
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Product.objects.filter(name='Invalid Price Product').count(), 0)

    def test_reject_product_with_empty_description(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + str(self.vendor_token))
        url = reverse('product-list-create')
        data = {
            'vendor': self.vendor_profile.pk,
            'name': 'Empty Description Product',
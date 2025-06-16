from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class AuthenticationTests(APITestCase):

    def setUp(self):
        self.username = 'testuser'
        self.password = 'testpassword'
        self.user = User.objects.create_user(username=self.username, password=self.password)

    def test_login(self):
        url = reverse('auth:login')
        data = {'username': self.username, 'password': self.password}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertTrue(response.cookies.get('access_token'))
        self.assertTrue(response.cookies.get('refresh_token'))

    def test_login_invalid_credentials(self):
        url = reverse('auth:login')
        data = {'username': self.username, 'password': 'wrongpassword'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_view(self):
        url = reverse('auth:login')
        data = {'username': self.username, 'password': self.password}
        response = self.client.post(url, data, format='json')
        access_token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        me_url = reverse('auth:me')
        response = self.client.get(me_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], self.username)

    def test_me_view_unauthorized(self):
        me_url = reverse('auth:me')
        response = self.client.get(me_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_token(self):
        url = reverse('auth:login')
        data = {'username': self.username, 'password': self.password}
        response = self.client.post(url, data, format='json')
        refresh_token = response.data['refresh']
        
        refresh_url = reverse('auth:refresh_token')
        
        # Simulate the refresh token being in the cookie
        self.client.cookies['refresh_token'] = refresh_token

        response = self.client.post(refresh_url, {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertTrue(response.cookies.get('access_token'))

    def test_logout(self):
        url = reverse('auth:login')
        data = {'username': self.username, 'password': self.password}
        response = self.client.post(url, data, format='json')
        refresh_token = response.data['refresh']
        access_token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')

        logout_url = reverse('auth:logout')
        response = self.client.post(logout_url, {'refresh': refresh_token}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access_token', response.cookies)
        self.assertEqual(response.cookies.get('access_token').value, '')
        self.assertIn('refresh_token', response.cookies)
        self.assertEqual(response.cookies.get('refresh_token').value, '')

        # Verify token is blacklisted
        try:
            RefreshToken(refresh_token).verify()
            self.fail("Refresh token should be blacklisted")
        except Exception:
            pass 

from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model

User = get_user_model()

class TestUserEndpoints(APITestCase):
	def setUp(self):
		self.admin = User.objects.create_superuser(
			email="admin@example.com", password="adminpass", first_name="Admin", last_name="User"
		)
		self.user = User.objects.create_user(
			email="user@example.com", password="userpass", first_name="Test", last_name="User"
		)

	def test_register(self):
		url = reverse("register")
		data = {
			"email": "newuser@example.com",
			"first_name": "New",
			"last_name": "User",
			"phone": "1234567890",
			"role": "CUSTOMER",
			"password": "newpass123",
			"confirm_password": "newpass123",
			"profile": {"address": "123 St", "country": "US"}
		}
		response = self.client.post(url, data, format="json")
		self.assertEqual(response.status_code, status.HTTP_201_CREATED)

	def test_login(self):
		url = reverse("login")
		data = {"email": "user@example.com", "password": "userpass"}
		response = self.client.post(url, data, format="json")
		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertIn("access", response.data)

	def test_profile_get(self):
		self.client.force_authenticate(user=self.user)
		url = reverse("profile")
		response = self.client.get(url)
		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(response.data["email"], self.user.email)

	def test_profile_patch(self):
		self.client.force_authenticate(user=self.user)
		url = reverse("update")
		data = {"phone": "9999999999"}
		response = self.client.patch(url, data, format="json")
		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.user.refresh_from_db()
		self.assertEqual(self.user.phone, "9999999999")

	def test_forgot_password(self):
		url = reverse("forgot-password")
		data = {"email": "user@example.com"}
		response = self.client.post(url, data, format="json")
		self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])

	def test_reset_password(self):
		self.client.force_authenticate(user=self.user)
		url = reverse("reset-password")
		data = {
			"email": "user@example.com",
			"token": "dummy",
			"new_password": "newuserpass",
			"confirm_password": "newuserpass"
		}
		response = self.client.post(url, data, format="json")
		self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])

	def test_admin_user_list(self):
		self.client.force_authenticate(user=self.admin)
		url = reverse("admin-user-list")
		response = self.client.get(url)
		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertTrue(len(response.data) >= 1)

	def test_admin_user_detail(self):
		self.client.force_authenticate(user=self.admin)
		url = reverse("admin-user-detail", args=[self.user.id])
		response = self.client.get(url)
		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(response.data["email"], self.user.email)

	def test_admin_user_patch(self):
		self.client.force_authenticate(user=self.admin)
		url = reverse("admin-user-detail", args=[self.user.id])
		data = {"phone": "8888888888"}
		response = self.client.patch(url, data, format="json")
		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.user.refresh_from_db()
		self.assertEqual(self.user.phone, "8888888888")

	def test_admin_user_delete(self):
		self.client.force_authenticate(user=self.admin)
		url = reverse("admin-user-detail", args=[self.user.id])
		response = self.client.delete(url)
		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.user.refresh_from_db()
		self.assertFalse(self.user.is_active)

	def test_admin_user_reactivate(self):
		self.client.force_authenticate(user=self.admin)
		self.user.is_active = False
		self.user.save()
		url = reverse("admin-user-reactivate", args=[self.user.id])
		response = self.client.post(url)
		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.user.refresh_from_db()
		self.assertTrue(self.user.is_active)

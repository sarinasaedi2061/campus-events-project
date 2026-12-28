from django.test import TestCase
from django.urls import reverse

from .models import User


class AuthenticationTests(TestCase):
    def test_student_signup(self):
        response = self.client.post(reverse('signup'), {
            'username': 'student1',
            'email': 'student1@example.com',
            'password1': 'StrongPass!123',
            'password2': 'StrongPass!123',
        })
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username='student1')
        self.assertEqual(user.role, User.Role.STUDENT)

    def test_signup_validation_errors_are_shown_to_user(self):
        User.objects.create_user(
            username='existing_student',
            email='existing@example.com',
            password='StrongPass!123',
        )
        response = self.client.post(reverse('signup'), {
            'username': 'existing_student',
            'email': 'new@example.com',
            'password1': 'StrongPass!123',
            'password2': 'StrongPass!123',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ثبت‌نام انجام نشد')
        self.assertContains(response, 'کاربری با آن نام کاربری وجود دارد')

    def test_login_logout(self):
        user = User.objects.create_user(
            username='loginstudent',
            password='StrongPass!123',
            role=User.Role.STUDENT,
        )
        response = self.client.post(reverse('login'), {
            'username': user.username,
            'password': 'StrongPass!123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.client.get(reverse('logout'))
        self.assertFalse(self.client.session.get('_auth_user_id'))

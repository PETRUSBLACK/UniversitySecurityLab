
from rest_framework.test import APITestCase
from rest_framework import status

from django.contrib.auth import get_user_model
from .models import Student


# Get the custom User model configured in Django
User = get_user_model()


class StudentAccessSecurityTests(APITestCase):

    # STEP 1: Prepare test users and student records
    def setUp(self):

        # Create a student account
        self.student_user = User.objects.create_user(
            username="peter_test",
            password="TestPassword123",
            role="STUDENT"
        )

        # Create two lecturer accounts
        self.john = User.objects.create_user(
            username="john_test",
            password="TestPassword123",
            role="LECTURER"
        )

        self.david = User.objects.create_user(
            username="david_test",
            password="TestPassword123",
            role="LECTURER"
        )

        # Create Peter's student profile
        self.student = Student.objects.create(
            user=self.student_user,
            student_id="STU101",
            department="Computer Science",
            level=300
        )

        # Assign Peter to John
        # David is deliberately not assigned
        self.student.lecturers.add(self.john)


    # STEP 2: Test that a student can access their own record
    def test_student_can_access_own_record(self):

        self.client.force_authenticate(
            user=self.student_user
        )

        response = self.client.get("/api/students/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["student_id"],
            "STU101"
        )


    # STEP 3: Test that an assigned lecturer can access a student
    def test_assigned_lecturer_can_access_student(self):

        self.client.force_authenticate(
            user=self.john
        )

        response = self.client.get(
            f"/api/students/{self.student.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["student_id"],
            "STU101"
        )


    # STEP 4: Test that an unassigned lecturer cannot access a student
    def test_unassigned_lecturer_cannot_access_student(self):

        self.client.force_authenticate(
            user=self.david
        )

        response = self.client.get(
            f"/api/students/{self.student.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )


    # STEP 5: Test that an administrator can access all student records
    def test_admin_can_access_all_students(self):

        self.admin = User.objects.create_superuser(
            username="admin_test",
            password="TestAdminPassword123",
            email="admin_test@example.com"
        )

        # Set the custom role to ADMIN
        self.admin.role = "ADMIN"
        self.admin.save()

        self.client.force_authenticate(
            user=self.admin
        )

        response = self.client.get("/api/students/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["student_id"],
            "STU101"
        )

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from companies.models import Company, CompanyMember
from .models import Team, TeamMember


User = get_user_model()


class CompanyMemberManagementTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username="adminuser",
            email="adminuser@example.com",
            password="StrongPass123!",
        )
        self.company = Company.objects.create(
            name="Acme",
            email="company@example.com",
        )
        CompanyMember.objects.create(
            company=self.company,
            user=self.admin_user,
            role="company_admin",
        )
        self.client.force_login(self.admin_user)

    def test_company_admin_can_create_company_user(self):
        response = self.client.post(reverse("teams"), {
            "form_name": "create_company_member",
            "username": "newlead",
            "email": "newlead@example.com",
            "password": "StrongPass123!",
            "company_role": "lead",
        })

        self.assertRedirects(response, reverse("teams"))
        user = User.objects.get(username="newlead")
        self.assertTrue(CompanyMember.objects.filter(
            company=self.company,
            user=user,
            role="lead",
        ).exists())

    def test_company_admin_can_update_company_role(self):
        user = User.objects.create_user(
            username="memberuser",
            email="memberuser@example.com",
            password="StrongPass123!",
        )
        company_member = CompanyMember.objects.create(
            company=self.company,
            user=user,
            role="member",
        )

        response = self.client.post(reverse("teams"), {
            "form_name": "update_company_member",
            "company_member_id": str(company_member.id),
            "company_role": "lead",
        })

        self.assertRedirects(response, reverse("teams"))
        company_member.refresh_from_db()
        self.assertEqual(company_member.role, "lead")

    def test_deleting_company_member_removes_team_memberships(self):
        user = User.objects.create_user(
            username="memberuser",
            email="memberuser@example.com",
            password="StrongPass123!",
        )
        company_member = CompanyMember.objects.create(
            company=self.company,
            user=user,
            role="member",
        )
        team = Team.objects.create(
            company=self.company,
            name="Backend",
        )
        TeamMember.objects.create(
            team=team,
            user=user,
            role="member",
        )

        response = self.client.post(reverse("teams"), {
            "form_name": "delete_company_member",
            "company_member_id": str(company_member.id),
        })

        self.assertRedirects(response, reverse("teams"))
        self.assertFalse(CompanyMember.objects.filter(id=company_member.id).exists())
        self.assertFalse(TeamMember.objects.filter(user=user, team=team).exists())

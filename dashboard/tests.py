from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from companies.models import Company, CompanyMember
from projects.models import Project
from teams.models import TeamMember


User = get_user_model()


class CompanyAdminProjectSetupTests(TestCase):
    def test_selected_team_lead_gets_company_lead_role(self):
        admin_user = User.objects.create_user(
            username="adminuser",
            email="adminuser@example.com",
            password="StrongPass123!",
        )
        lead_user = User.objects.create_user(
            username="leaduser",
            email="leaduser@example.com",
            password="StrongPass123!",
        )
        company = Company.objects.create(
            name="Acme",
            email="company@example.com",
        )
        CompanyMember.objects.create(
            company=company,
            user=admin_user,
            role="company_admin",
        )
        lead_company_member = CompanyMember.objects.create(
            company=company,
            user=lead_user,
            role="member",
        )

        self.client.force_login(admin_user)
        response = self.client.post(reverse("dashboard"), {
            "form_name": "create_admin_project",
            "project_name": "Internal Tools",
            "project_description": "Build internal operations tools",
            "team_name": "Ops Team",
            "team_department": "Operations",
            "team_lead": str(lead_user.id),
            "status": "not_started",
            "priority": "medium",
        })

        self.assertRedirects(response, reverse("dashboard"))
        lead_company_member.refresh_from_db()
        self.assertEqual(lead_company_member.role, "lead")
        self.assertTrue(TeamMember.objects.filter(user=lead_user, role="lead").exists())
        self.assertTrue(Project.objects.filter(name="Internal Tools").exists())

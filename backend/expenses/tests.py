from decimal import Decimal

from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from .models import Expense


class ExpenseWorkflowTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="expense-owner", password="safe-password"
        )
        self.client.force_authenticate(self.user)
        response = self.client.post(
            "/api/businesses/", {"name": "Expense Test Shop"}, format="json"
        )
        self.assertEqual(response.status_code, 201)

    def test_expense_crud_and_summary_respect_date_filters(self):
        expense = self.client.post(
            "/api/expenses/",
            {
                "title": "Shop rent",
                "description": "February rent",
                "category": "rent",
                "amount": "1250.00",
                "payment_method": "mpesa_manual",
                "date": "2026-02-12",
            },
            format="json",
        )
        self.assertEqual(expense.status_code, 201)
        self.assertEqual(expense.data["recorded_by"], self.user.pk)

        self.client.post(
            "/api/expenses/",
            {
                "title": "Internet",
                "category": "internet",
                "amount": "75.00",
                "payment_method": "cash",
                "date": "2026-03-03",
            },
            format="json",
        )
        summary = self.client.get(
            "/api/expenses/summary/?start_date=2026-02-01&end_date=2026-02-28"
        )
        self.assertEqual(summary.status_code, 200)
        self.assertEqual(summary.data["total_expenses"], Decimal("1250.00"))
        self.assertEqual(summary.data["expense_count"], 1)
        self.assertEqual(summary.data["by_category"][0]["category"], "rent")
        expenses = self.client.get(
            "/api/expenses/?start_date=2026-02-01&end_date=2026-02-28"
        )
        self.assertEqual(len(expenses.data), 1)

        updated = self.client.patch(
            f"/api/expenses/{expense.data['id']}/",
            {"amount": "1300.00"},
            format="json",
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data["amount"], "1300.00")
        deleted = self.client.delete(f"/api/expenses/{expense.data['id']}/")
        self.assertEqual(deleted.status_code, 204)
        self.assertFalse(Expense.objects.filter(pk=expense.data["id"]).exists())

    def test_expenses_are_business_scoped_and_date_range_is_validated(self):
        self.client.post(
            "/api/expenses/",
            {
                "title": "Water bill",
                "category": "water",
                "amount": "30.00",
                "payment_method": "cash",
            },
            format="json",
        )
        outsider = User.objects.create_user(
            username="expense-outsider", password="safe-password"
        )
        self.client.force_authenticate(outsider)
        self.assertEqual(self.client.get("/api/expenses/").data, [])
        self.assertEqual(
            self.client.get("/api/expenses/?start_date=not-a-date").status_code,
            400,
        )

import re

from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from accounts.views import CurrentUserView, RegisterView
from businesses.views import BusinessViewSet
from dashboard.views import DashboardView
from customers.views import CustomerViewSet
from expenses.views import ExpenseViewSet
from inventory.views import ProductViewSet, StockMovementViewSet
from reports.views import ReportsView
from sales.views import SaleViewSet
from suppliers.views import PurchaseViewSet, SupplierViewSet
from frontend.views import frontend_app

router = DefaultRouter()
router.register("businesses", BusinessViewSet, basename="business")
router.register("products", ProductViewSet, basename="product")
router.register("stock-movements", StockMovementViewSet, basename="stock-movement")
router.register("customers", CustomerViewSet, basename="customer")
router.register("sales", SaleViewSet, basename="sale")
router.register("expenses", ExpenseViewSet, basename="expense")
router.register("suppliers", SupplierViewSet, basename="supplier")
router.register("purchases", PurchaseViewSet, basename="purchase")

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path("api/dashboard/", DashboardView.as_view(), name="dashboard"),
    path("api/reports/", ReportsView.as_view(), name="reports"),
    path("api/auth/register/", RegisterView.as_view(), name="register"),
    path("api/auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/auth/me/", CurrentUserView.as_view(), name="current_user"),
    path("api/", include(router.urls)),
    re_path(
        rf"^(?!api(?:/|$))(?!static(?:/|$))(?!admin(?:/|$))"
        rf"(?!{re.escape(settings.ADMIN_URL)}).*$",
        frontend_app,
        name="frontend",
    ),
]

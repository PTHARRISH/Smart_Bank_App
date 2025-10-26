from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from banking.views import (
    AccountViewSet,
    AdminAccountApprovalView,
    AdminAccountDetailView,
    AdminAccountListView,
    AdminAccountStatusUpdateView,
    AdminKYCVerificationView,
    AdminUserDetailView,
    AdminUserListView,
    AdminUserStatusUpdateView,
    KYCDocumentUploadView,
    UserLoginView,
    UserProfileView,
    UserRegistrationView,
)

router = DefaultRouter()
router.register(r"accounts", AccountViewSet, basename="account")

app_name = "banking"

urlpatterns = [
    path("auth/register/", UserRegistrationView.as_view(), name="register"),
    path("auth/login/", UserLoginView.as_view(), name="login"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/profile/", UserProfileView.as_view(), name="profile"),
    path("auth/kyc/upload/", KYCDocumentUploadView.as_view(), name="kyc_upload"),
    path("", include(router.urls)),
    path("admin/users/", AdminUserListView.as_view(), name="admin_user_list"),
    path(
        "admin/users/<int:pk>/", AdminUserDetailView.as_view(), name="admin_user_detail"
    ),
    path(
        "admin/users/<int:pk>/status/",
        AdminUserStatusUpdateView.as_view(),
        name="admin_user_status",
    ),
    path(
        "admin/users/<int:pk>/verify-kyc/",
        AdminKYCVerificationView.as_view(),
        name="admin_kyc_verify",
    ),
    path("admin/accounts/", AdminAccountListView.as_view(), name="admin_account_list"),
    path(
        "admin/accounts/<str:account_number>/",
        AdminAccountDetailView.as_view(),
        name="admin_account_detail",
    ),
    path(
        "admin/accounts/<str:account_number>/approve/",
        AdminAccountApprovalView.as_view(),
        name="admin_account_approve",
    ),
    path(
        "admin/accounts/<str:account_number>/status/",
        AdminAccountStatusUpdateView.as_view(),
        name="admin_account_status",
    ),
]

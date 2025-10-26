from django.db.models import Count
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from banking.models import Account, User
from banking.permissions import IsAdminUser, IsCustomer
from banking.serializers import (
    AccountApprovalSerializer,
    AccountCreateSerializer,
    AccountSerializer,
    AccountStatusSerializer,
    AdminAccountListSerializer,
    AdminUserListSerializer,
    KYCDocumentSerializer,
    UserLoginSerializer,
    UserProfileSerializer,
    UserRegistrationSerializer,
)


@extend_schema(
    tags=["Authentication"],
    summary="Register new customer",
    description="Register a new customer account. Automatically generates JWT tokens upon successful registration.",
    responses={
        201: OpenApiResponse(description="User registered successfully"),
        400: OpenApiResponse(description="Validation error"),
    },
)
class UserRegistrationView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "message": "User registered successfully",
                "user": UserProfileSerializer(user).data,
                "tokens": {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                },
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema(
    tags=["Authentication"],
    summary="User login",
    description="Login with username and password. Returns JWT access and refresh tokens.",
    responses={
        200: OpenApiResponse(description="Login successful"),
        400: OpenApiResponse(description="Invalid credentials"),
    },
)
class UserLoginView(generics.GenericAPIView):
    serializer_class = UserLoginSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "message": "Login successful",
                "user": UserProfileSerializer(user).data,
                "tokens": {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                },
            },
            status=status.HTTP_200_OK,
        )


@extend_schema(
    tags=["Authentication"],
    summary="Get/Update user profile",
    description="Retrieve or update the current authenticated user's profile information.",
)
class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


@extend_schema(
    tags=["KYC"],
    summary="Upload KYC documents",
    description="Upload KYC documents (Aadhaar, Passport, Driver's License, etc.). Required before creating bank accounts.",
    responses={
        200: OpenApiResponse(description="KYC documents uploaded successfully"),
        400: OpenApiResponse(description="KYC already verified or validation error"),
    },
)
class KYCDocumentUploadView(generics.UpdateAPIView):
    serializer_class = KYCDocumentSerializer
    permission_classes = [IsAuthenticated, IsCustomer]

    def get_object(self):
        return self.request.user

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        if instance.kyc_verified:
            return Response(
                {"detail": "KYC is already verified. Cannot upload new documents."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return Response(
            {
                "message": "KYC documents uploaded successfully. Pending admin approval.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


@extend_schema(tags=["Accounts"])
class AccountViewSet(viewsets.ModelViewSet):
    serializer_class = AccountSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "account_number"

    def get_queryset(self):
        user = self.request.user
        if user.is_bank_admin():
            return Account.objects.all().select_related(
                "owner", "approved_by", "created_by"
            )
        else:
            return Account.objects.filter(owner=user).select_related(
                "approved_by", "created_by"
            )

    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == "create":
            return AccountCreateSerializer
        return AccountSerializer

    @extend_schema(
        summary="Create new bank account",
        description="Create a new bank account. Requires KYC documents to be uploaded and verified. "
        "Each user can have one account of each type (Saving, Current, FD). "
        "Account will be in pending status until approved by admin.",
        responses={
            201: OpenApiResponse(description="Account created successfully"),
            400: OpenApiResponse(
                description="KYC not uploaded or duplicate account type"
            ),
        },
    )
    def create(self, request, *args, **kwargs):
        """Create new account"""
        serializer = self.get_serializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        account = serializer.save()

        return Response(
            {
                "message": "Account created successfully. Pending admin approval.",
                "data": AccountSerializer(account).data,
            },
            status=status.HTTP_201_CREATED,
        )

    @extend_schema(
        summary="Get account balance",
        description="Retrieve the current balance of a specific account.",
        responses={
            200: OpenApiResponse(description="Balance retrieved successfully"),
            403: OpenApiResponse(description="Not authorized to view this account"),
        },
    )
    @action(detail=True, methods=["get"], permission_classes=[IsAuthenticated])
    def balance(self, request, account_number=None):
        account = self.get_object()
        if not (account.owner == request.user or request.user.is_bank_admin()):
            return Response(
                {"detail": "You do not have permission to view this account balance."},
                status=status.HTTP_403_FORBIDDEN,
            )

        return Response(
            {
                "account_number": account.account_number,
                "account_type": account.get_account_type_display(),
                "balance": account.balance,
                "status": account.get_status_display(),
            },
            status=status.HTTP_200_OK,
        )


@extend_schema(
    tags=["Admin - Users"],
    summary="List all users",
    description="Get a list of all registered users with their account counts. Admin only.",
)
class AdminUserListView(generics.ListAPIView):
    serializer_class = AdminUserListSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get_queryset(self):
        return User.objects.annotate(account_count=Count("accounts")).order_by(
            "-date_joined"
        )


@extend_schema(
    tags=["Admin - Users"],
    summary="Get/Update user details",
    description="Retrieve or update user information. Admin only.",
)
class AdminUserDetailView(generics.RetrieveUpdateAPIView):

    queryset = User.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]


@extend_schema(
    tags=["Admin - Users"],
    summary="Activate/Deactivate user",
    description="Change user account status to active or inactive. Admin only.",
    responses={
        200: OpenApiResponse(description="User status updated successfully"),
        400: OpenApiResponse(description="Invalid action"),
    },
)
class AdminUserStatusUpdateView(generics.UpdateAPIView):
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated, IsAdminUser]

    def patch(self, request, *args, **kwargs):
        user = self.get_object()
        action = request.data.get("action")

        if action == "activate":
            user.is_active = True
            user.save()
            message = "User activated successfully"
        elif action == "deactivate":
            user.is_active = False
            user.save()
            message = "User deactivated successfully"
        else:
            return Response(
                {"detail": "Invalid action. Use 'activate' or 'deactivate'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {"message": message, "user": UserProfileSerializer(user).data},
            status=status.HTTP_200_OK,
        )


@extend_schema(
    tags=["Admin - Users"],
    summary="Verify user KYC",
    description="Verify a user's KYC documents. User must have uploaded documents first. Admin only.",
    responses={
        200: OpenApiResponse(description="KYC verified successfully"),
        400: OpenApiResponse(description="User has not uploaded KYC documents"),
    },
)
class AdminKYCVerificationView(generics.UpdateAPIView):
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request, *args, **kwargs):
        user = self.get_object()
        if not user.has_kyc_documents():
            return Response(
                {"detail": "User has not uploaded KYC documents yet."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.verify_kyc(verified_by_user=request.user)

        return Response(
            {
                "message": "KYC verified successfully",
                "user": UserProfileSerializer(user).data,
            },
            status=status.HTTP_200_OK,
        )


@extend_schema(
    tags=["Admin - Accounts"],
    summary="List all accounts",
    description="Get a list of all bank accounts with optional filters. Admin only.",
    parameters=[
        OpenApiParameter(
            name="status",
            description="Filter by account status (pending, active, rejected, suspended, closed)",
            required=False,
            type=str,
        ),
        OpenApiParameter(
            name="account_type",
            description="Filter by account type (saving, current, fd)",
            required=False,
            type=str,
        ),
    ],
)
class AdminAccountListView(generics.ListAPIView):
    queryset = Account.objects.all().select_related("owner", "approved_by")
    serializer_class = AdminAccountListSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get_queryset(self):
        queryset = super().get_queryset()
        status_filter = self.request.query_params.get("status", None)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        account_type = self.request.query_params.get("account_type", None)
        if account_type:
            queryset = queryset.filter(account_type=account_type)

        return queryset.order_by("-created_at")


@extend_schema(
    tags=["Admin - Accounts"],
    summary="Get account details",
    description="Retrieve detailed information about a specific account. Admin only.",
)
class AdminAccountDetailView(generics.RetrieveAPIView):
    queryset = Account.objects.all()
    serializer_class = AccountSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    lookup_field = "account_number"


@extend_schema(
    tags=["Admin - Accounts"],
    summary="Approve or reject account",
    description="Approve or reject a pending account application. "
    "Rejection requires a reason. Admin only.",
    responses={
        200: OpenApiResponse(description="Account status updated successfully"),
        400: OpenApiResponse(
            description="Account already approved/rejected or invalid action"
        ),
    },
)
class AdminAccountApprovalView(generics.UpdateAPIView):
    queryset = Account.objects.all()
    serializer_class = AccountApprovalSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    lookup_field = "account_number"

    def update(self, request, *args, **kwargs):
        account = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        action = serializer.validated_data["action"]

        if action == "approve":
            if account.status == Account.AccountStatus.ACTIVE:
                return Response(
                    {"detail": "Account is already approved."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            account.approve(admin_user=request.user)
            message = "Account approved successfully"

        elif action == "reject":
            if account.status == Account.AccountStatus.REJECTED:
                return Response(
                    {"detail": "Account is already rejected."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            rejection_reason = serializer.validated_data.get("rejection_reason", "")
            account.reject(admin_user=request.user, reason=rejection_reason)
            message = "Account rejected successfully"

        return Response(
            {"message": message, "account": AccountSerializer(account).data},
            status=status.HTTP_200_OK,
        )


@extend_schema(
    tags=["Admin - Accounts"],
    summary="Update account status",
    description="Suspend or activate an account. Use 'suspend' for temporary deactivation "
    "or 'activate' to reactivate. Admin only.",
    responses={
        200: OpenApiResponse(description="Account status updated successfully"),
        400: OpenApiResponse(description="Invalid action or account pending approval"),
    },
)
class AdminAccountStatusUpdateView(generics.UpdateAPIView):
    queryset = Account.objects.all()
    serializer_class = AccountStatusSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    lookup_field = "account_number"

    def patch(self, request, *args, **kwargs):
        account = self.get_object()
        action = request.data.get("action")

        if action == "suspend":
            reason = request.data.get("reason", "")
            account.suspend(admin_user=request.user, reason=reason)
            message = "Account suspended successfully"
        elif action == "activate":
            if account.status == Account.AccountStatus.PENDING:
                return Response(
                    {"detail": "Please approve the account first."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            account.status = Account.AccountStatus.ACTIVE
            account.save()
            message = "Account activated successfully"
        else:
            return Response(
                {"detail": "Invalid action. Use 'suspend' or 'activate'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {"message": message, "account": AccountSerializer(account).data},
            status=status.HTTP_200_OK,
        )

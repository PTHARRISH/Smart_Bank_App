from decimal import Decimal

from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from .models import Account, User


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, required=True, validators=[validate_password]
    )
    password_confirm = serializers.CharField(write_only=True, required=True)
    email = serializers.EmailField(
        required=True, validators=[UniqueValidator(queryset=User.objects.all())]
    )
    mobile_number = serializers.CharField(
        required=True, validators=[UniqueValidator(queryset=User.objects.all())]
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "password",
            "password_confirm",
            "first_name",
            "last_name",
            "mobile_number",
            "date_of_birth",
            "address",
            "role",
        ]
        extra_kwargs = {
            "first_name": {"required": True},
            "last_name": {"required": True},
            "role": {"read_only": True}, 
        }

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password": "Password fields didn't match."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        validated_data["role"] = User.UserRole.CUSTOMER

        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()

        return user


class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)

    def validate(self, attrs):
        username = attrs.get("username")
        password = attrs.get("password")

        if username and password:
            user = authenticate(
                request=self.context.get("request"),
                username=username,
                password=password,
            )

            if not user:
                raise serializers.ValidationError(
                    "Unable to log in with provided credentials."
                )

            if not user.is_active:
                raise serializers.ValidationError("User account is disabled.")

        else:
            raise serializers.ValidationError('Must include "username" and "password".')

        attrs["user"] = user
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    role_display = serializers.CharField(source="get_role_display", read_only=True)
    has_kyc = serializers.BooleanField(source="has_kyc_documents", read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "mobile_number",
            "date_of_birth",
            "address",
            "role",
            "role_display",
            "kyc_verified",
            "has_kyc",
            "is_verified",
            "is_active",
            "date_joined",
        ]
        read_only_fields = ["id", "username", "role", "kyc_verified", "is_verified"]


class KYCDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "kyc_document_type",
            "kyc_document_number",
            "kyc_document_file",
            "kyc_verified",
        ]
        read_only_fields = ["kyc_verified"]

    def validate(self, attrs):
        if not attrs.get("kyc_document_type"):
            raise serializers.ValidationError(
                {"kyc_document_type": "Document type is required"}
            )
        if not attrs.get("kyc_document_number"):
            raise serializers.ValidationError(
                {"kyc_document_number": "Document number is required"}
            )
        if not attrs.get("kyc_document_file"):
            raise serializers.ValidationError(
                {"kyc_document_file": "Document file is required"}
            )
        return attrs


class AccountSerializer(serializers.ModelSerializer):
    account_type_display = serializers.CharField(
        source="get_account_type_display", read_only=True
    )
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    owner_name = serializers.CharField(source="owner.get_full_name", read_only=True)
    owner_mobile = serializers.CharField(source="owner.mobile_number", read_only=True)
    can_transact = serializers.BooleanField(read_only=True)

    class Meta:
        model = Account
        fields = [
            "id",
            "account_number",
            "account_type",
            "account_type_display",
            "owner",
            "owner_name",
            "owner_mobile",
            "balance",
            "initial_deposit",
            "status",
            "status_display",
            "approved_by",
            "approved_at",
            "rejection_reason",
            "fd_tenure_months",
            "fd_interest_rate",
            "fd_maturity_date",
            "can_transact",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "account_number",
            "owner",
            "balance",
            "status",
            "approved_by",
            "approved_at",
        ]

    def validate_initial_deposit(self, value):
        if value < Decimal("0.00"):
            raise serializers.ValidationError("Initial deposit cannot be negative")
        return value

    def validate(self, attrs):
        account_type = attrs.get("account_type")
        initial_deposit = attrs.get("initial_deposit")
        min_deposits = {
            Account.AccountType.SAVING: Decimal("1000.00"),
            Account.AccountType.CURRENT: Decimal("5000.00"),
            Account.AccountType.FD: Decimal("10000.00"),
        }

        min_deposit = min_deposits.get(account_type, Decimal("1000.00"))
        if initial_deposit < min_deposit:
            raise serializers.ValidationError(
                {
                    "initial_deposit": f"Minimum initial deposit for {account_type} account is ₹{min_deposit}"
                }
            )
        if account_type == Account.AccountType.FD:
            if not attrs.get("fd_tenure_months"):
                raise serializers.ValidationError(
                    {
                        "fd_tenure_months": "FD tenure is required for Fixed Deposit accounts"
                    }
                )
            if not attrs.get("fd_interest_rate"):
                raise serializers.ValidationError(
                    {
                        "fd_interest_rate": "Interest rate is required for Fixed Deposit accounts"
                    }
                )

        return attrs


class AccountCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = [
            "account_type",
            "initial_deposit",
            "fd_tenure_months",
            "fd_interest_rate",
        ]

    def validate(self, attrs):
        user = self.context["request"].user
        account_type = attrs.get("account_type")
        if not user.has_kyc_documents():
            raise serializers.ValidationError(
                "KYC documents must be uploaded before creating an account. "
                "Please upload your KYC documents first."
            )
        existing_account = Account.objects.filter(
            owner=user, account_type=account_type
        ).exists()

        if existing_account:
            account_type_names = {
                Account.AccountType.SAVING: "Saving Account",
                Account.AccountType.CURRENT: "Current Account",
                Account.AccountType.FD: "Fixed Deposit Account",
            }
            raise serializers.ValidationError(
                {
                    "account_type": f"You already have a {account_type_names.get(account_type)}. "
                    f"Only one account of each type is allowed per user."
                }
            )

        initial_deposit = attrs.get("initial_deposit")
        min_deposits = {
            Account.AccountType.SAVING: Decimal("1000.00"),
            Account.AccountType.CURRENT: Decimal("5000.00"),
            Account.AccountType.FD: Decimal("10000.00"),
        }

        min_deposit = min_deposits.get(account_type, Decimal("1000.00"))
        if initial_deposit < min_deposit:
            raise serializers.ValidationError(
                {
                    "initial_deposit": f"Minimum initial deposit is ₹{min_deposit} for this account type"
                }
            )
        if account_type == Account.AccountType.FD:
            if not attrs.get("fd_tenure_months"):
                raise serializers.ValidationError(
                    {"fd_tenure_months": "FD tenure is required"}
                )
            if not attrs.get("fd_interest_rate"):
                raise serializers.ValidationError(
                    {"fd_interest_rate": "Interest rate is required"}
                )
            from datetime import timedelta

            from django.utils import timezone

            tenure_months = attrs.get("fd_tenure_months")
            maturity_date = timezone.now().date() + timedelta(days=tenure_months * 30)
            attrs["fd_maturity_date"] = maturity_date

        return attrs

    def create(self, validated_data):
        user = self.context["request"].user
        validated_data["owner"] = user
        validated_data["status"] = Account.AccountStatus.PENDING
        account = Account(**validated_data)
        account.created_by = user
        account.save()

        return account


class AccountApprovalSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=["approve", "reject"], required=True)
    rejection_reason = serializers.CharField(
        required=False, allow_blank=True, max_length=500
    )

    def validate(self, attrs):
        if attrs["action"] == "reject" and not attrs.get("rejection_reason"):
            raise serializers.ValidationError(
                {
                    "rejection_reason": "Rejection reason is required when rejecting an account"
                }
            )
        return attrs


class AccountStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ["status", "rejection_reason"]

    def validate_status(self, value):
        allowed_statuses = [
            Account.AccountStatus.ACTIVE,
            Account.AccountStatus.SUSPENDED,
            Account.AccountStatus.CLOSED,
        ]
        if value not in allowed_statuses:
            raise serializers.ValidationError("Invalid status value")
        return value


class AdminUserListSerializer(serializers.ModelSerializer):
    role_display = serializers.CharField(source="get_role_display", read_only=True)
    account_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "mobile_number",
            "role",
            "role_display",
            "kyc_verified",
            "is_verified",
            "is_active",
            "account_count",
            "date_joined",
        ]


class AdminAccountListSerializer(serializers.ModelSerializer):
    account_type_display = serializers.CharField(
        source="get_account_type_display", read_only=True
    )
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    owner_name = serializers.CharField(source="owner.get_full_name", read_only=True)
    owner_mobile = serializers.CharField(source="owner.mobile_number", read_only=True)

    class Meta:
        model = Account
        fields = [
            "id",
            "account_number",
            "account_type",
            "account_type_display",
            "owner",
            "owner_name",
            "owner_mobile",
            "balance",
            "status",
            "status_display",
            "created_at",
            "approved_at",
        ]

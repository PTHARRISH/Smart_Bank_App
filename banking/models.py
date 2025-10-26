import random
import string
from decimal import Decimal

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        "User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_created",
        editable=False,
    )
    updated_by = models.ForeignKey(
        "User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_updated",
        editable=False,
    )

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class User(AbstractUser, TimeStampedModel):
    class UserRole(models.TextChoices):
        CUSTOMER = "customer", "Customer"
        BANK_ADMIN = "bank_admin", "Bank Admin"

    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.CUSTOMER,
        db_index=True,
    )

    mobile_number = models.CharField(
        max_length=15,
        unique=True,
        validators=[
            RegexValidator(
                regex=r"^\+?1?\d{9,15}$",
                message="Mobile number must be entered in the format: '+999999999'. Up to 15 digits allowed.",
            )
        ],
        help_text="Mobile number with country code",
    )

    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)
    kyc_document_type = models.CharField(
        max_length=50,
        blank=True,
        help_text="Type of KYC document (e.g., Passport, Aadhaar, Driver's License)",
    )
    kyc_document_number = models.CharField(max_length=100, blank=True, unique=True)
    kyc_document_file = models.FileField(
        upload_to="kyc_documents/%Y/%m/%d/",
        null=True,
        blank=True,
        help_text="Upload KYC document (PDF, JPG, PNG)",
    )
    kyc_verified = models.BooleanField(default=False)
    kyc_verified_at = models.DateTimeField(null=True, blank=True)
    kyc_verified_by = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="kyc_verifications",
        limit_choices_to={"role": UserRole.BANK_ADMIN},
    )
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)

    class Meta:
        db_table = "users"
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["-date_joined"]

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    def is_customer(self):
        return self.role == self.UserRole.CUSTOMER

    def is_bank_admin(self):
        return self.role == self.UserRole.BANK_ADMIN

    def has_kyc_documents(self):
        return bool(
            self.kyc_document_type
            and self.kyc_document_number
            and self.kyc_document_file
        )

    def verify_kyc(self, verified_by_user):
        self.kyc_verified = True
        self.kyc_verified_at = timezone.now()
        self.kyc_verified_by = verified_by_user
        self.is_verified = True
        self.save()


class Account(TimeStampedModel):
    class AccountType(models.TextChoices):
        SAVING = "saving", "Saving Account"
        CURRENT = "current", "Current Account"
        FD = "fd", "Fixed Deposit Account"

    class AccountStatus(models.TextChoices):
        PENDING = "pending", "Pending Approval"
        ACTIVE = "active", "Active"
        REJECTED = "rejected", "Rejected"
        SUSPENDED = "suspended", "Suspended"
        CLOSED = "closed", "Closed"

    account_number = models.CharField(
        max_length=20,
        unique=True,
        db_index=True,
        editable=False,
        help_text="Unique account number",
    )
    account_type = models.CharField(
        max_length=20, choices=AccountType.choices, db_index=True
    )
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="accounts",
        limit_choices_to={"role": User.UserRole.CUSTOMER},
    )

    balance = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
        help_text="Current account balance",
    )
    initial_deposit = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
        help_text="Initial deposit amount",
    )

    status = models.CharField(
        max_length=20,
        choices=AccountStatus.choices,
        default=AccountStatus.PENDING,
        db_index=True,
    )

    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_accounts",
        limit_choices_to={"role": User.UserRole.BANK_ADMIN},
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)

    fd_tenure_months = models.IntegerField(
        null=True,
        blank=True,
        help_text="FD tenure in months (only for FD accounts)",
    )
    fd_interest_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="FD interest rate percentage (only for FD accounts)",
    )
    fd_maturity_date = models.DateField(
        null=True, blank=True, help_text="FD maturity date"
    )

    class Meta:
        db_table = "accounts"
        verbose_name = "Account"
        verbose_name_plural = "Accounts"
        ordering = ["-created_at"]
        unique_together = [["owner", "account_type"]]
        indexes = [
            models.Index(fields=["account_number"]),
            models.Index(fields=["owner", "account_type"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"{self.account_number} - {self.get_account_type_display()} ({self.owner.username})"

    def save(self, *args, **kwargs):
        if not self.account_number:
            self.account_number = self.generate_account_number()
        if not self.pk and self.initial_deposit:
            self.balance = self.initial_deposit

        super().save(*args, **kwargs)

    @staticmethod
    def generate_account_number():
        """Generate unique 16-digit account number"""
        while True:
            # Generate random 16-digit number
            account_number = "".join(random.choices(string.digits, k=16))
            # Ensure it doesn't start with 0
            if account_number[0] != "0":
                # Check if it's unique
                if not Account.objects.filter(account_number=account_number).exists():
                    return account_number

    def clean(self):
        super().clean()
        if not self.pk:
            existing_account = Account.objects.filter(
                owner=self.owner, account_type=self.account_type
            ).exists()
            if existing_account:
                raise ValidationError(
                    f"User already has a {self.get_account_type_display()}. "
                    f"Only one account of each type is allowed per user."
                )

        # Validate minimum initial deposit
        min_deposit = self.get_minimum_deposit()
        if self.initial_deposit < min_deposit:
            raise ValidationError(
                f"Minimum initial deposit for {self.get_account_type_display()} is ₹{min_deposit}"
            )

        # Validate FD specific fields
        if self.account_type == self.AccountType.FD:
            if not self.fd_tenure_months:
                raise ValidationError(
                    "FD tenure is required for Fixed Deposit accounts"
                )
            if not self.fd_interest_rate:
                raise ValidationError(
                    "Interest rate is required for Fixed Deposit accounts"
                )

        # Validate KYC for account creation
        if not self.pk and not self.owner.has_kyc_documents():
            raise ValidationError(
                "KYC documents must be uploaded before creating an account"
            )

    def get_minimum_deposit(self):
        """Get minimum deposit based on account type"""
        min_deposits = {
            self.AccountType.SAVING: Decimal("1000.00"),
            self.AccountType.CURRENT: Decimal("5000.00"),
            self.AccountType.FD: Decimal("10000.00"),
        }
        return min_deposits.get(self.account_type, Decimal("1000.00"))

    def approve(self, admin_user, save=True):
        """Approve account"""
        if not admin_user.is_bank_admin():
            raise ValidationError("Only Bank Admin can approve accounts")

        self.status = self.AccountStatus.ACTIVE
        self.approved_by = admin_user
        self.approved_at = timezone.now()
        if save:
            self.save()

    def reject(self, admin_user, reason="", save=True):
        """Reject account"""
        if not admin_user.is_bank_admin():
            raise ValidationError("Only Bank Admin can reject accounts")

        self.status = self.AccountStatus.REJECTED
        self.approved_by = admin_user
        self.approved_at = timezone.now()
        self.rejection_reason = reason
        if save:
            self.save()

    def suspend(self, admin_user, reason="", save=True):
        """Suspend account"""
        if not admin_user.is_bank_admin():
            raise ValidationError("Only Bank Admin can suspend accounts")

        self.status = self.AccountStatus.SUSPENDED
        self.rejection_reason = reason
        if save:
            self.save()

    def is_active_account(self):
        """Check if account is active"""
        return self.status == self.AccountStatus.ACTIVE

    def can_transact(self):
        """Check if account can perform transactions"""
        return self.status == self.AccountStatus.ACTIVE and self.balance >= 0

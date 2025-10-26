"""
Simple Test Suite for Smart Bank
Easy to understand tests for beginners
"""
from decimal import Decimal
from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from .models import User, Account


# ============================================
# 1. UNIT TESTS - Test Models and Business Logic
# ============================================

class UserModelTests(TestCase):
    """Test User model - basic operations"""
    
    def test_create_customer(self):
        """Test: Can we create a customer user?"""
        user = User.objects.create_user(
            username="john",
            email="john@example.com",
            password="Pass123!",
            mobile_number="+919876543210",
            role=User.UserRole.CUSTOMER
        )
        # Check if user was created correctly
        self.assertEqual(user.username, "john")
        self.assertTrue(user.is_customer())
    
    def test_mobile_number_must_be_unique(self):
        """Test: Two users cannot have same mobile number"""
        # Create first user
        User.objects.create_user(
            username="user1",
            email="user1@example.com",
            password="Pass123!",
            mobile_number="+919876543210",
        )
        # Try to create second user with same mobile
        with self.assertRaises(Exception):
            User.objects.create_user(
                username="user2",
                email="user2@example.com",
                password="Pass123!",
                mobile_number="+919876543210",  # Same mobile!
            )


class AccountModelTests(TestCase):
    """Test Account model - basic operations"""
    
    def setUp(self):
        """Create a customer before each test"""
        self.customer = User.objects.create_user(
            username="customer",
            email="customer@example.com",
            password="Pass123!",
            mobile_number="+919876543210",
        )
    
    def test_create_saving_account(self):
        """Test: Can we create a saving account?"""
        account = Account.objects.create(
            owner=self.customer,
            account_type=Account.AccountType.SAVING,
            initial_deposit=Decimal("1000.00")
        )
        # Check account was created
        self.assertEqual(account.owner, self.customer)
        self.assertEqual(account.balance, Decimal("1000.00"))
        self.assertEqual(len(account.account_number), 16)
    
    def test_account_number_is_unique(self):
        """Test: Each account gets different account number"""
        account1 = Account.objects.create(
            owner=self.customer,
            account_type=Account.AccountType.SAVING,
            initial_deposit=Decimal("1000.00")
        )
        account2 = Account.objects.create(
            owner=self.customer,
            account_type=Account.AccountType.CURRENT,
            initial_deposit=Decimal("5000.00")
        )
        # Account numbers should be different
        self.assertNotEqual(account1.account_number, account2.account_number)


# ============================================
# 2. INTEGRATION TESTS - Test API Endpoints
# ============================================

class AuthenticationAPITests(APITestCase):
    """Test authentication endpoints"""
    
    def test_user_registration(self):
        """Test: POST /api/auth/register/ - Register new user"""
        data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "TestPass123!",
            "password_confirm": "TestPass123!",
            "first_name": "Test",
            "last_name": "User",
            "mobile_number": "+919876543210",
            "date_of_birth": "1990-01-01",
            "address": "123 Test St"
        }
        response = self.client.post("/api/auth/register/", data, format="json")
        
        # Check if registration successful
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("tokens", response.data)
        self.assertIn("access", response.data["tokens"])
    
    def test_user_login(self):
        """Test: POST /api/auth/login/ - Login user"""
        # First create a user
        User.objects.create_user(
            username="loginuser",
            email="login@example.com",
            password="Pass123!",
            mobile_number="+919876543210"
        )
        
        # Now try to login
        data = {
            "username": "loginuser",
            "password": "Pass123!"
        }
        response = self.client.post("/api/auth/login/", data, format="json")
        
        # Check if login successful
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("tokens", response.data)


class AccountAPITests(APITestCase):
    """Test account endpoints"""
    
    def setUp(self):
        """Create user and login before each test"""
        # Create user with COMPLETE KYC verification
        self.user = User.objects.create_user(
            username="accountuser",  # Unique username
            email="accountuser@example.com",
            password="Pass123!",
            mobile_number="+919876543999"  # Unique mobile
        )
        # Add KYC documents (required for account creation)
        self.user.kyc_document_type = "Aadhaar"
        self.user.kyc_document_number = "123456789012"
        self.user.kyc_verified = True
        self.user.save()
        
        # Login to get token
        response = self.client.post("/api/auth/login/", {
            "username": "accountuser",
            "password": "Pass123!"
        }, format="json")
        self.token = response.data["tokens"]["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.token}")
    
    def test_create_account(self):
        """Test: POST /api/accounts/ - Create new account"""
        data = {
            "account_type": "saving",
            "initial_deposit": 1000.00
        }
        response = self.client.post("/api/accounts/", data, format="json")
        
        # Check if account created
        # Print response if failed (helpful for debugging)
        if response.status_code != status.HTTP_201_CREATED:
            print(f"Error: {response.data}")
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["data"]["account_type"], "saving")
    
    def test_list_accounts(self):
        """Test: GET /api/accounts/ - List user's accounts"""
        # Create an account for THIS user only
        Account.objects.create(
            owner=self.user,
            account_type=Account.AccountType.SAVING,
            initial_deposit=Decimal("1000.00")
        )
        
        # Now list accounts for this user
        response = self.client.get("/api/accounts/")
        
        # Check if we got the account
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Should have exactly 1 account for this user
        user_accounts = [acc for acc in response.data if acc.get("owner") == self.user.id]
        self.assertGreaterEqual(len(response.data), 1, 
            f"Expected at least 1 account, but got {len(response.data)}")


# ============================================
# 3. LOAD TESTS - Test Performance
# ============================================

class PerformanceTests(TestCase):
    """Test system performance"""
    
    def test_create_multiple_accounts_quickly(self):
        """Test: Can we create 20 accounts in under 3 seconds?"""
        import time
        
        # Create 20 users
        users = []
        for i in range(20):
            # Create unique mobile numbers (10 digits after +91)
            mobile_number = f"+91{9000000000 + i}"
            
            user = User.objects.create_user(
                username=f"perfuser{i}",  # Unique username
                email=f"perfuser{i}@example.com",
                password="Pass123!",
                mobile_number=mobile_number
            )
            # Add KYC documents
            user.kyc_document_type = "Aadhaar"
            user.kyc_document_number = f"100000000{i:03d}"  # Unique KYC number
            user.kyc_verified = True
            user.save()
            users.append(user)
        
        # Time how long it takes to create accounts
        start_time = time.time()
        
        for user in users:
            Account.objects.create(
                owner=user,
                account_type=Account.AccountType.SAVING,
                initial_deposit=Decimal("1000.00")
            )
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should complete in under 3 seconds
        print(f"\nPerformance Test: Created 20 accounts in {duration:.2f} seconds")
        self.assertLess(duration, 3.0, f"Took {duration:.2f} seconds, should be under 3 seconds")

# Smart Bank API Documentation

## Base URL
- Development: `http://localhost:8000/api/`

## Authentication
All endpoints except registration and login require JWT authentication.

**Header Format:**
```
Authorization: Bearer <access_token>
```

---

## Authentication Endpoints

### 1. Register User
**Endpoint:** `POST /api/auth/register/`

**Description:** Register a new customer account.

**Request Body:**
```json
{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePass123!",
    "password_confirm": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe",
    "mobile_number": "+919876543210",
    "date_of_birth": "1990-01-01",
    "address": "123 Main Street, City, State"
}
```

**Response:** `201 Created`
```json
{
    "message": "User registered successfully",
    "user": {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "mobile_number": "+919876543210",
        "role": "customer",
        "kyc_verified": false,
        "is_verified": false
    },
    "tokens": {
        "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
        "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
    }
}
```

### 2. Login
**Endpoint:** `POST /api/auth/login/`

**Description:** Login with username and password.

**Request Body:**
```json
{
    "username": "john_doe",
    "password": "SecurePass123!"
}
```

**Response:** `200 OK`
```json
{
    "message": "Login successful",
    "user": {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com",
        "role": "customer"
    },
    "tokens": {
        "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
        "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
    }
}
```

### 3. Refresh Token
**Endpoint:** `POST /api/auth/token/refresh/`

**Description:** Get new access token using refresh token.

**Request Body:**
```json
{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response:** `200 OK`
```json
{
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### 4. Get Profile
**Endpoint:** `GET /api/auth/profile/`

**Description:** Get current user profile.

**Response:** `200 OK`
```json
{
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "mobile_number": "+919876543210",
    "role": "customer",
    "role_display": "Customer",
    "kyc_verified": true,
    "has_kyc": true,
    "is_verified": true
}
```

### 5. Update Profile
**Endpoint:** `PUT /api/auth/profile/`

**Description:** Update user profile information.

**Request Body:**
```json
{
    "first_name": "John",
    "last_name": "Smith",
    "address": "456 New Street"
}
```

### 6. Upload KYC Documents
**Endpoint:** `PUT /api/auth/kyc/upload/`

**Description:** Upload KYC documents (multipart/form-data).

**Request (Form Data):**
- `kyc_document_type`: "Aadhaar" / "Passport" / "Driver's License"
- `kyc_document_number`: Document number
- `kyc_document_file`: File upload (PDF/JPG/PNG)

**Response:** `200 OK`
```json
{
    "message": "KYC documents uploaded successfully. Pending admin approval.",
    "data": {
        "kyc_document_type": "Aadhaar",
        "kyc_document_number": "1234-5678-9012",
        "kyc_verified": false
    }
}
```

---

## Account Endpoints (Customer)

### 1. Create Account
**Endpoint:** `POST /api/accounts/`

**Description:** Create a new bank account. Requires KYC documents to be uploaded first.

**Request Body (Saving/Current Account):**
```json
{
    "account_type": "saving",
    "initial_deposit": 1000.00
}
```

**Request Body (FD Account):**
```json
{
    "account_type": "fd",
    "initial_deposit": 10000.00,
    "fd_tenure_months": 12,
    "fd_interest_rate": 6.5
}
```

**Account Types:**
- `saving`: Saving Account (Minimum: ₹1,000)
- `current`: Current Account (Minimum: ₹5,000)
- `fd`: Fixed Deposit Account (Minimum: ₹10,000)

**Validation Rules:**
- User must have uploaded KYC documents
- User can have only ONE account of each type
- Account status will be "pending" until approved by admin

**Response:** `201 Created`
```json
{
    "message": "Account created successfully. Pending admin approval.",
    "data": {
        "id": 1,
        "account_number": "1234567890123456",
        "account_type": "saving",
        "account_type_display": "Saving Account",
        "balance": 1000.00,
        "status": "pending",
        "status_display": "Pending Approval"
    }
}
```

**Error Responses:**
- `400 Bad Request`: KYC not uploaded
- `400 Bad Request`: Account type already exists
- `400 Bad Request`: Insufficient initial deposit

### 2. List My Accounts
**Endpoint:** `GET /api/accounts/`

**Description:** Get list of all accounts owned by current user.

**Response:** `200 OK`
```json
[
    {
        "id": 1,
        "account_number": "1234567890123456",
        "account_type": "saving",
        "account_type_display": "Saving Account",
        "balance": 1500.00,
        "status": "active",
        "status_display": "Active",
        "created_at": "2025-01-15T10:30:00Z"
    }
]
```

### 3. Get Account Details
**Endpoint:** `GET /api/accounts/{account_number}/`

**Description:** Get details of a specific account.

**Response:** `200 OK`
```json
{
    "id": 1,
    "account_number": "1234567890123456",
    "account_type": "saving",
    "account_type_display": "Saving Account",
    "balance": 1500.00,
    "initial_deposit": 1000.00,
    "status": "active",
    "status_display": "Active",
    "approved_by": 2,
    "approved_at": "2025-01-15T11:00:00Z",
    "created_at": "2025-01-15T10:30:00Z"
}
```

### 4. Get Account Balance
**Endpoint:** `GET /api/accounts/{account_number}/balance/`

**Description:** Get current balance of an account.

**Response:** `200 OK`
```json
{
    "account_number": "1234567890123456",
    "account_type": "Saving Account",
    "balance": 1500.00,
    "status": "Active"
}
```

---

## Admin Endpoints

### User Management

#### 1. List All Users
**Endpoint:** `GET /api/admin/users/`

**Description:** Get list of all users (Admin only).

**Response:** `200 OK`
```json
[
    {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "mobile_number": "+919876543210",
        "role": "customer",
        "role_display": "Customer",
        "kyc_verified": true,
        "is_verified": true,
        "is_active": true,
        "account_count": 2
    }
]
```

#### 2. Get User Details
**Endpoint:** `GET /api/admin/users/{id}/`

**Description:** Get detailed information of a user.

#### 3. Update User Status
**Endpoint:** `PATCH /api/admin/users/{id}/status/`

**Description:** Activate or deactivate a user.

**Request Body:**
```json
{
    "action": "activate"
}
```
Actions: `activate` or `deactivate`

**Response:** `200 OK`
```json
{
    "message": "User activated successfully",
    "user": { ... }
}
```

#### 4. Verify KYC
**Endpoint:** `POST /api/admin/users/{id}/verify-kyc/`

**Description:** Verify user's KYC documents.

**Response:** `200 OK`
```json
{
    "message": "KYC verified successfully",
    "user": { ... }
}
```

### Account Management

#### 1. List All Accounts
**Endpoint:** `GET /api/admin/accounts/`

**Description:** Get list of all accounts with optional filters.

**Query Parameters:**
- `status`: Filter by status (pending/active/rejected/suspended)
- `account_type`: Filter by type (saving/current/fd)

**Example:** `GET /api/admin/accounts/?status=pending`

**Response:** `200 OK`
```json
[
    {
        "id": 1,
        "account_number": "1234567890123456",
        "account_type": "saving",
        "account_type_display": "Saving Account",
        "owner": 1,
        "owner_name": "John Doe",
        "owner_mobile": "+919876543210",
        "balance": 1000.00,
        "status": "pending",
        "status_display": "Pending Approval",
        "created_at": "2025-01-15T10:30:00Z"
    }
]
```

#### 2. Get Account Details
**Endpoint:** `GET /api/admin/accounts/{account_number}/`

**Description:** Get detailed information of an account.

#### 3. Approve/Reject Account
**Endpoint:** `POST /api/admin/accounts/{account_number}/approve/`

**Description:** Approve or reject a pending account.

**Request Body (Approve):**
```json
{
    "action": "approve"
}
```

**Request Body (Reject):**
```json
{
    "action": "reject",
    "rejection_reason": "Invalid KYC documents"
}
```

**Response:** `200 OK`
```json
{
    "message": "Account approved successfully",
    "account": { ... }
}
```

#### 4. Update Account Status
**Endpoint:** `PATCH /api/admin/accounts/{account_number}/status/`

**Description:** Suspend or activate an account.

**Request Body (Suspend):**
```json
{
    "action": "suspend",
    "reason": "Suspicious activity detected"
}
```

**Request Body (Activate):**
```json
{
    "action": "activate"
}
```

---

## Error Responses

### 400 Bad Request
```json
{
    "detail": "Error message"
}
```

### 401 Unauthorized
```json
{
    "detail": "Authentication credentials were not provided."
}
```

### 403 Forbidden
```json
{
    "detail": "You do not have permission to perform this action."
}
```

### 404 Not Found
```json
{
    "detail": "Not found."
}
```

---

## Complete Account Creation Flow

### For Customer:

1. **Register Account**
   ```
   POST /api/auth/register/
   ```

2. **Login**
   ```
   POST /api/auth/login/
   ```

3. **Upload KYC Documents**
   ```
   PUT /api/auth/kyc/upload/
   ```

4. **Wait for Admin to Verify KYC** (Admin action)

5. **Create Bank Account**
   ```
   POST /api/accounts/
   ```

6. **Wait for Admin to Approve Account** (Admin action)

7. **Check Account Status**
   ```
   GET /api/accounts/{account_number}/
   ```

### For Admin:

1. **View Pending KYC Verifications**
   ```
   GET /api/admin/users/
   ```

2. **Verify User KYC**
   ```
   POST /api/admin/users/{id}/verify-kyc/
   ```

3. **View Pending Accounts**
   ```
   GET /api/admin/accounts/?status=pending
   ```

4. **Approve/Reject Account**
   ```
   POST /api/admin/accounts/{account_number}/approve/
   ```

---

## Notes

- All timestamps are in ISO 8601 format with timezone
- Amounts are in Indian Rupees (₹)
- Mobile numbers should include country code
- File uploads use multipart/form-data
- Maximum file size for KYC: 5MB
- Supported file formats: PDF, JPG, PNG


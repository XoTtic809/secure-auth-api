# Secure Authentication API

A production-ready RESTful API for user authentication featuring JWT tokens, password hashing, and SQLite database for persistent user storage.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![JWT](https://img.shields.io/badge/JWT-2.8.0-orange.svg)
![Database](https://img.shields.io/badge/Database-SQLite-lightgrey.svg)

## 🚀 Features

- **JWT Token Authentication**: Secure, stateless authentication with JSON Web Tokens
- **Password Security**: PBKDF2-SHA256 hashing with salt
- **Database Persistence**: SQLite database for production-ready user storage
- **User Management**: Complete CRUD operations for user accounts
- **Input Validation**: Comprehensive validation for all user inputs
- **RESTful Design**: Clean API endpoints following REST principles
- **Error Handling**: Detailed error messages and proper HTTP status codes

## 📋 Requirements

- Python 3.8 or higher
- Flask 3.0.0
- Flask-SQLAlchemy 3.1.1
- PyJWT 2.8.0

## 🔧 Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/secure-auth-api.git
cd secure-auth-api
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

The server will start on `http://localhost:5000` and automatically create the SQLite database.

## 🧪 Testing

Run the automated test suite:
```bash
python test_api.py
```

This will test all endpoints including registration, login, profile management, and more.

## 📚 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Authentication
All protected endpoints require a JWT token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

---

### **POST** `/api/register`
Register a new user account.

**Request Body:**
```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Password Requirements:**
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- At least one special character

**Success Response (201):**
```json
{
  "message": "User registered successfully",
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "created_at": "2025-02-08T12:00:00",
    "last_login": null,
    "is_active": true
  },
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Error Responses:**
- `400` - Invalid input or weak password
- `409` - Username or email already exists

---

### **POST** `/api/login`
Login and receive JWT token.

**Request Body:**
```json
{
  "username": "johndoe",
  "password": "SecurePass123!"
}
```

Note: You can use either username or email for login.

**Success Response (200):**
```json
{
  "message": "Login successful",
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "created_at": "2025-02-08T12:00:00",
    "last_login": "2025-02-08T13:00:00",
    "is_active": true
  },
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 86400
}
```

**Error Responses:**
- `400` - Missing credentials
- `401` - Invalid credentials
- `403` - Account deactivated

---

### **GET** `/api/profile`
Get current user profile. **Requires authentication.**

**Headers:**
```
Authorization: Bearer <your_jwt_token>
```

**Success Response (200):**
```json
{
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "created_at": "2025-02-08T12:00:00",
    "last_login": "2025-02-08T13:00:00",
    "is_active": true
  }
}
```

**Error Responses:**
- `401` - Missing or invalid token

---

### **PUT** `/api/profile`
Update user profile. **Requires authentication.**

**Headers:**
```
Authorization: Bearer <your_jwt_token>
```

**Request Body:**
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "email": "jane@example.com"
}
```

**Success Response (200):**
```json
{
  "message": "Profile updated successfully",
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "jane@example.com",
    "first_name": "Jane",
    "last_name": "Smith",
    "created_at": "2025-02-08T12:00:00",
    "last_login": "2025-02-08T13:00:00",
    "is_active": true
  }
}
```

**Error Responses:**
- `400` - Invalid input
- `401` - Missing or invalid token
- `409` - Email already in use

---

### **POST** `/api/change-password`
Change user password. **Requires authentication.**

**Headers:**
```
Authorization: Bearer <your_jwt_token>
```

**Request Body:**
```json
{
  "current_password": "SecurePass123!",
  "new_password": "NewSecurePass456!"
}
```

**Success Response (200):**
```json
{
  "message": "Password changed successfully"
}
```

**Error Responses:**
- `400` - Weak new password
- `401` - Invalid current password or missing token

---

### **DELETE** `/api/account`
Delete user account. **Requires authentication.**

**Headers:**
```
Authorization: Bearer <your_jwt_token>
```

**Success Response (200):**
```json
{
  "message": "Account deleted successfully"
}
```

**Error Responses:**
- `401` - Missing or invalid token
- `500` - Deletion failed

---

### **GET** `/api/verify`
Verify if JWT token is valid. **Requires authentication.**

**Headers:**
```
Authorization: Bearer <your_jwt_token>
```

**Success Response (200):**
```json
{
  "message": "Token is valid",
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "created_at": "2025-02-08T12:00:00",
    "last_login": "2025-02-08T13:00:00",
    "is_active": true
  }
}
```

**Error Responses:**
- `401` - Invalid or expired token

---

## 🔐 Example Usage with cURL

### Register a User
```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "password": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

### Login
```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "password": "SecurePass123!"
  }'
```

### Get Profile (with token)
```bash
curl -X GET http://localhost:5000/api/profile \
  -H "Authorization: Bearer YOUR_JWT_TOKEN_HERE"
```

### Update Profile
```bash
curl -X PUT http://localhost:5000/api/profile \
  -H "Authorization: Bearer YOUR_JWT_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Jane",
    "email": "jane@example.com"
  }'
```

### Change Password
```bash
curl -X POST http://localhost:5000/api/change-password \
  -H "Authorization: Bearer YOUR_JWT_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "current_password": "SecurePass123!",
    "new_password": "NewSecurePass456!"
  }'
```

## 🛡️ Security Features

### Password Security
- **PBKDF2-SHA256** hashing algorithm
- **Salt** automatically generated per password
- Strength validation on registration and password changes

### Token Security
- **JWT tokens** with 24-hour expiration
- **HS256 algorithm** for signing
- Tokens verified on every protected request

### Input Validation
- Email format validation
- Username format validation (alphanumeric only)
- Password strength requirements
- SQL injection protection via SQLAlchemy ORM

### Database Security
- Passwords never stored in plain text
- Parameterized queries prevent SQL injection
- User table indexed for performance

## 🏗️ Project Structure

```
secure-auth-api/
├── app.py              # Main application file
├── test_api.py         # Automated test suite
├── requirements.txt    # Python dependencies
├── README.md          # This file
├── users.db           # SQLite database (created on first run)
└── .gitignore         # Git ignore rules
```

## ⚙️ Configuration

### JWT Settings
Edit in `app.py`:
```python
JWT_EXPIRATION_HOURS = 24  # Token expiration time
JWT_ALGORITHM = 'HS256'    # Signing algorithm
```

### Database
The API uses SQLite by default. For production with PostgreSQL:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:pass@localhost/dbname'
```

### Secret Key
**Important**: Set a secure secret key via environment variable:
```bash
export SECRET_KEY="your-very-secure-random-string-here"
python app.py
```

## 📊 Database Schema

### Users Table
| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| username | String(80) | Unique username |
| email | String(120) | Unique email |
| password_hash | String(255) | Hashed password |
| first_name | String(50) | First name |
| last_name | String(50) | Last name |
| created_at | DateTime | Account creation timestamp |
| last_login | DateTime | Last login timestamp |
| is_active | Boolean | Account status |

## 🚀 Production Deployment

For production use:

1. **Use PostgreSQL** instead of SQLite
2. **Set secure SECRET_KEY** via environment variables
3. **Use HTTPS** for all API calls
4. **Add rate limiting** (e.g., Flask-Limiter)
5. **Enable CORS** if needed (Flask-CORS)
6. **Add logging** for security events
7. **Set up monitoring** and error tracking
8. **Use a production WSGI server** (Gunicorn, uWSGI)

## 📝 License

MIT License - See LICENSE file for details

## 👨‍💻 Author

Ethan Lynn
- GitHub: [@XoTtic809](https://github.com/XoTtic809)
- Portfolio: [ethanlynn.dev](https://ethanlynn.dev)

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

---

**Built with security in mind for modern web applications.**

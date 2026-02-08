"""
Secure Authentication API
A RESTful API for user authentication with JWT tokens, password hashing,
and SQLite database for persistent user storage.
"""

from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime, timedelta
import jwt
import os
import re

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# JWT Configuration
JWT_EXPIRATION_HOURS = 24
JWT_ALGORITHM = 'HS256'

# Initialize database
db = SQLAlchemy(app)


# ============================================================================
# DATABASE MODELS
# ============================================================================

class User(db.Model):
    """User model for database storage"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def to_dict(self):
        """Convert user object to dictionary (excluding password)"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'created_at': self.created_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'is_active': self.is_active
        }


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_password_strength(password):
    """
    Validate password meets security requirements
    Returns (is_valid, message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter"
    
    if not any(c.islower() for c in password):
        return False, "Password must contain at least one lowercase letter"
    
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one digit"
    
    if not any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password):
        return False, "Password must contain at least one special character"
    
    return True, "Password is strong"


def generate_jwt_token(user_id):
    """Generate JWT token for user"""
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS),
        'iat': datetime.utcnow()
    }
    token = jwt.encode(payload, app.config['SECRET_KEY'], algorithm=JWT_ALGORITHM)
    return token


def decode_jwt_token(token):
    """Decode and verify JWT token"""
    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=[JWT_ALGORITHM])
        return payload['user_id']
    except jwt.ExpiredSignatureError:
        return None  # Token expired
    except jwt.InvalidTokenError:
        return None  # Invalid token


def token_required(f):
    """Decorator to require valid JWT token for protected routes"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Get token from Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]  # Format: "Bearer <token>"
            except IndexError:
                return jsonify({'error': 'Invalid token format. Use: Bearer <token>'}), 401
        
        if not token:
            return jsonify({'error': 'Authentication token is missing'}), 401
        
        # Verify token
        user_id = decode_jwt_token(token)
        if user_id is None:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Get user from database
        user = User.query.get(user_id)
        if not user or not user.is_active:
            return jsonify({'error': 'User not found or inactive'}), 401
        
        # Pass user to the route function
        return f(user, *args, **kwargs)
    
    return decorated


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/')
def home():
    """API information endpoint"""
    return jsonify({
        'name': 'Secure Authentication API',
        'version': '1.0.0',
        'description': 'RESTful API with JWT authentication and SQLite database',
        'endpoints': {
            'POST /api/register': 'Register new user',
            'POST /api/login': 'Login and get JWT token',
            'GET /api/profile': 'Get user profile (requires token)',
            'PUT /api/profile': 'Update user profile (requires token)',
            'POST /api/change-password': 'Change password (requires token)',
            'DELETE /api/account': 'Delete account (requires token)',
            'GET /api/verify': 'Verify token validity (requires token)'
        },
        'authentication': 'JWT Bearer Token',
        'token_header': 'Authorization: Bearer <your_token>'
    }), 200


@app.route('/api/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['username', 'email', 'password']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({'error': f'{field} is required'}), 400
    
    username = data['username'].strip()
    email = data['email'].strip().lower()
    password = data['password']
    
    # Validate username
    if len(username) < 3:
        return jsonify({'error': 'Username must be at least 3 characters'}), 400
    
    if not username.isalnum():
        return jsonify({'error': 'Username must contain only letters and numbers'}), 400
    
    # Validate email
    if not validate_email(email):
        return jsonify({'error': 'Invalid email format'}), 400
    
    # Validate password strength
    is_valid, message = validate_password_strength(password)
    if not is_valid:
        return jsonify({'error': message}), 400
    
    # Check if user already exists
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Username already exists'}), 409
    
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered'}), 409
    
    # Create new user
    password_hash = generate_password_hash(password, method='pbkdf2:sha256')
    
    new_user = User(
        username=username,
        email=email,
        password_hash=password_hash,
        first_name=data.get('first_name', ''),
        last_name=data.get('last_name', '')
    )
    
    try:
        db.session.add(new_user)
        db.session.commit()
        
        # Generate token for immediate login
        token = generate_jwt_token(new_user.id)
        
        return jsonify({
            'message': 'User registered successfully',
            'user': new_user.to_dict(),
            'token': token
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Registration failed', 'details': str(e)}), 500


@app.route('/api/login', methods=['POST'])
def login():
    """Login and receive JWT token"""
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username and password are required'}), 400
    
    username = data['username'].strip()
    password = data['password']
    
    # Find user (allow login with username or email)
    user = User.query.filter(
        (User.username == username) | (User.email == username.lower())
    ).first()
    
    if not user:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Check if account is active
    if not user.is_active:
        return jsonify({'error': 'Account is deactivated'}), 403
    
    # Verify password
    if not check_password_hash(user.password_hash, password):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.session.commit()
    
    # Generate JWT token
    token = generate_jwt_token(user.id)
    
    return jsonify({
        'message': 'Login successful',
        'user': user.to_dict(),
        'token': token,
        'expires_in': JWT_EXPIRATION_HOURS * 3600  # seconds
    }), 200


@app.route('/api/profile', methods=['GET'])
@token_required
def get_profile(user):
    """Get current user profile"""
    return jsonify({
        'user': user.to_dict()
    }), 200


@app.route('/api/profile', methods=['PUT'])
@token_required
def update_profile(user):
    """Update user profile"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Update allowed fields
    if 'first_name' in data:
        user.first_name = data['first_name'].strip()
    
    if 'last_name' in data:
        user.last_name = data['last_name'].strip()
    
    if 'email' in data:
        new_email = data['email'].strip().lower()
        if not validate_email(new_email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Check if email is already taken by another user
        existing_user = User.query.filter_by(email=new_email).first()
        if existing_user and existing_user.id != user.id:
            return jsonify({'error': 'Email already in use'}), 409
        
        user.email = new_email
    
    try:
        db.session.commit()
        return jsonify({
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Update failed', 'details': str(e)}), 500


@app.route('/api/change-password', methods=['POST'])
@token_required
def change_password(user):
    """Change user password"""
    data = request.get_json()
    
    if not data or not data.get('current_password') or not data.get('new_password'):
        return jsonify({'error': 'Current password and new password are required'}), 400
    
    current_password = data['current_password']
    new_password = data['new_password']
    
    # Verify current password
    if not check_password_hash(user.password_hash, current_password):
        return jsonify({'error': 'Current password is incorrect'}), 401
    
    # Validate new password strength
    is_valid, message = validate_password_strength(new_password)
    if not is_valid:
        return jsonify({'error': message}), 400
    
    # Check if new password is different from current
    if check_password_hash(user.password_hash, new_password):
        return jsonify({'error': 'New password must be different from current password'}), 400
    
    # Update password
    user.password_hash = generate_password_hash(new_password, method='pbkdf2:sha256')
    
    try:
        db.session.commit()
        return jsonify({
            'message': 'Password changed successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Password change failed', 'details': str(e)}), 500


@app.route('/api/account', methods=['DELETE'])
@token_required
def delete_account(user):
    """Delete user account"""
    try:
        db.session.delete(user)
        db.session.commit()
        return jsonify({
            'message': 'Account deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Account deletion failed', 'details': str(e)}), 500


@app.route('/api/verify', methods=['GET'])
@token_required
def verify_token(user):
    """Verify token is valid"""
    return jsonify({
        'message': 'Token is valid',
        'user': user.to_dict()
    }), 200


# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

def init_db():
    """Initialize database tables"""
    with app.app_context():
        db.create_all()
        print("✓ Database initialized successfully")


# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    print("=" * 60)
    print("Secure Authentication API")
    print("=" * 60)
    print("Features:")
    print("  ✓ JWT Token Authentication")
    print("  ✓ SQLite Database (users.db)")
    print("  ✓ Password Hashing (PBKDF2-SHA256)")
    print("  ✓ User Registration & Login")
    print("  ✓ Profile Management")
    print("  ✓ Password Change")
    print("  ✓ Account Deletion")
    print("=" * 60)
    print("\nStarting server on http://localhost:5000")
    print("Use the test_api.py script to test endpoints\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

"""
Authentication Core Package.

This sub-package holds the essential, low-level components for security,
including password hashing, JWT handling, and core authentication logic.
"""
# This file makes the 'core' directory a Python package.

from .security import create_access_token, verify_password, get_password_hash
from .auth_backend import get_current_active_user, get_current_superuser
from .two_factor_auth import TwoFactorAuthManager

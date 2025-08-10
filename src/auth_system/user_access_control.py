"""
User Access Control Module (RBAC).

This module implements a Role-Based Access Control (RBAC) system.
It defines roles, permissions, and provides FastAPI dependencies to enforce
access control on specific API endpoints.
"""
from enum import Enum
from typing import List, Set
from functools import wraps
from fastapi import Depends, HTTPException, status

from src.app_core.logger import logger
from src.database.models import User
from src.auth_system.core.auth_backend import get_current_active_user

# --- Permission Definitions ---
class Permission(str, Enum):
    """Enumeration of all possible permissions in the system."""
    VIEW_DASHBOARD = "view_dashboard"
    EXECUTE_TRADES = "execute_trades"
    MANAGE_STRATEGIES = "manage_strategies"
    VIEW_REPORTS = "view_reports"
    MANAGE_USERS = "manage_users"
    ADMIN_ACCESS = "admin_access"


# --- Role Definitions ---
# Roles are collections of permissions.
ROLES: dict[str, Set[Permission]] = {
    "viewer": {
        Permission.VIEW_DASHBOARD,
        Permission.VIEW_REPORTS
    },
    "trader": {
        Permission.VIEW_DASHBOARD,
        Permission.VIEW_REPORTS,
        Permission.EXECUTE_TRADES,
        Permission.MANAGE_STRATEGIES
    },
    "admin": {
        Permission.VIEW_DASHBOARD,
        Permission.VIEW_REPORTS,
        Permission.EXECUTE_TRADES,
        Permission.MANAGE_STRATEGIES,
        Permission.MANAGE_USERS
    },
    "superuser": {p for p in Permission} # Superuser has all permissions
}

def get_user_permissions(user: User) -> Set[Permission]:
    """
    Retrieves the set of permissions for a given user based on their role.
    In a real system, a user might have multiple roles.

    Args:
        user: The user model instance.

    Returns:
        A set of Permission enums.
    """
    # This is a simplified implementation. A real system might store roles
    # in the database, possibly in a many-to-many relationship with users.
    if user.is_superuser:
        return ROLES["superuser"]

    # Assuming a 'role' attribute on the user model for simplicity.
    user_role = getattr(user, 'role', 'viewer') # Default to 'viewer'
    return ROLES.get(user_role, set())


# --- FastAPI Dependency for Permission-based Access Control ---

def require_permissions(required_permissions: List[Permission]):
    """
    This is a dependency factory. It creates a FastAPI dependency that
    checks if the current user has the required permissions.

    Args:
        required_permissions: A list of permissions required to access an endpoint.
    """
    required_set = set(required_permissions)

    def dependency(current_user: User = Depends(get_current_active_user)) -> User:
        """The actual dependency that will be used in endpoint definitions."""
        user_permissions = get_user_permissions(current_user)

        if not required_set.issubset(user_permissions):
            logger.warning(
                f"User '{current_user.username}' with permissions {user_permissions} "
                f"attempted to access an endpoint requiring {required_set}."
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have sufficient permissions to access this resource.",
            )

        logger.debug(f"User '{current_user.username}' granted access based on permissions.")
        return current_user

    return dependency

# --- Example Usage in a FastAPI endpoint ---
#
# from fastapi import APIRouter
#
# router = APIRouter()
#
# @router.post(
#     "/strategies/",
#     dependencies=[Depends(require_permissions([Permission.MANAGE_STRATEGIES]))]
# )
# async def create_strategy(strategy_data: dict, current_user: User = Depends(get_current_active_user)):
#     # The code here will only execute if the user has the 'MANAGE_STRATEGIES' permission.
#     return {"message": f"Strategy created by {current_user.username}"}
#

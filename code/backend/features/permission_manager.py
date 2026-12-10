"""
/features/permission_manager.py

Implements the permission manager to manage permissions associated with a feature
"""

# Importing from local modules
from core.config import PermissionSettings

# Loading the permission IDs from the .env file
permissions = PermissionSettings()

# Maps each HTTP method and route template to the permission it requires.
# Keys must match request.scope["route"].path, i.e. the full path including
# the router prefix, with path parameters left as {name}.
PERMISSION_MAPPER: dict[str, dict[str, int]] = {
    "GET": {
        "/users/view/all": permissions.PERM_VIEW_ALL_USERS,
        "/users/view/{user_id}": permissions.PERM_VIEW_USER,
        "/permissions/view/all": permissions.PERM_VIEW_ALL_PERMISSIONS,
        "/roles/view/all": permissions.PERM_VIEW_ALL_ROLES,
    },
    "POST": {
        "/users/add": permissions.PERM_CREATE_USER,
        "/roles/add": permissions.PERM_CREATE_ROLE,
    },
    "PUT": {
        "/users/update/password": permissions.PERM_UPDATE_USER_PASSWORD,
        "/users/suspend": permissions.PERM_SUSPEND_USER,
    },
    "DELETE": {
        "/users/remove": permissions.PERM_DELETE_USER,
        "/roles/delete/{role_id}": permissions.PERM_DELETE_ROLE,
    }
}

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
        "/audit/query-logs": permissions.PERM_VIEW_AUDIT_LOGS,
        "/audit/query-logs/{query_id}": permissions.PERM_VIEW_AUDIT_LOGS,
        "/audit/data-changes": permissions.PERM_VIEW_AUDIT_LOGS,
        "/audit/pii-policies": permissions.PERM_VIEW_AUDIT_LOGS,
        "/audit/pii-policies/{policy_id}": permissions.PERM_VIEW_AUDIT_LOGS,
        "/users/view/all": permissions.PERM_VIEW_ALL_USERS,
        "/users/view/{user_id}": permissions.PERM_VIEW_USER,
        "/permissions/view/all": permissions.PERM_VIEW_ALL_PERMISSIONS,
        "/roles/view/all": permissions.PERM_VIEW_ALL_ROLES,
        "/roles/view/{role_id}": permissions.PERM_VIEW_ALL_ROLES,
        "/research/view/all": permissions.PERM_VIEW_RESEARCH,
        "/research/view/{research_id}": permissions.PERM_VIEW_RESEARCH,
        "/research/members/{research_id}": permissions.PERM_VIEW_RESEARCH,
        "/research/deliverables/view/all": permissions.PERM_VIEW_RESEARCH,
        "/research/deliverables/view/{deliverable_id}": permissions.PERM_VIEW_RESEARCH,
        "/research/deliverables/assignees/{deliverable_id}": permissions.PERM_VIEW_RESEARCH,
    },
    "POST": {
        "/audit/pii-policies": permissions.PERM_MANAGE_PII_POLICIES,
        "/users/add": permissions.PERM_CREATE_USER,
        "/roles/add": permissions.PERM_CREATE_ROLE,
        "/research/add": permissions.PERM_MANAGE_RESEARCH,
        "/research/members/add": permissions.PERM_MANAGE_RESEARCH,
        "/research/deliverables/add": permissions.PERM_MANAGE_DELIVERABLES,
        "/research/deliverables/assignees/add": permissions.PERM_MANAGE_DELIVERABLES,
    },
    "PUT": {
        "/audit/pii-policies/{policy_id}": permissions.PERM_MANAGE_PII_POLICIES,
        "/users/update/password": permissions.PERM_UPDATE_USER_PASSWORD,
        "/users/suspend": permissions.PERM_SUSPEND_USER,
        "/research/update": permissions.PERM_MANAGE_RESEARCH,
        "/research/deliverables/update": permissions.PERM_MANAGE_DELIVERABLES,
    },
    "DELETE": {
        "/audit/pii-policies/{policy_id}": permissions.PERM_MANAGE_PII_POLICIES,
        "/users/remove": permissions.PERM_DELETE_USER,
        "/roles/delete/{role_id}": permissions.PERM_DELETE_ROLE,
        "/research/remove/{research_id}": permissions.PERM_MANAGE_RESEARCH,
        "/research/members/remove/{research_id}/{user_id}": permissions.PERM_MANAGE_RESEARCH,
        "/research/deliverables/remove/{deliverable_id}": permissions.PERM_MANAGE_DELIVERABLES,
        "/research/deliverables/assignees/remove/{deliverable_id}/{user_id}": permissions.PERM_MANAGE_DELIVERABLES,
    }
}

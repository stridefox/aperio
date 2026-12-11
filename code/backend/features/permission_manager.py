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
        "/audit/query-logs/view/all": permissions.PERM_VIEW_AUDIT_LOGS,
        "/audit/query-logs/view/{query_id}": permissions.PERM_VIEW_AUDIT_LOGS,
        "/audit/data-changes/view/all": permissions.PERM_VIEW_AUDIT_LOGS,
        "/audit/pii-policies/view/all": permissions.PERM_VIEW_AUDIT_LOGS,
        "/audit/pii-policies/view/{policy_id}": permissions.PERM_VIEW_AUDIT_LOGS,
        "/users/view/all": permissions.PERM_VIEW_ALL_USERS,
        "/users/view/{user_id}": permissions.PERM_VIEW_USER,
        "/permissions/view/all": permissions.PERM_VIEW_ALL_PERMISSIONS,
        "/roles/view/all": permissions.PERM_VIEW_ALL_ROLES,
        "/roles/view/{role_id}": permissions.PERM_VIEW_ALL_ROLES,
        "/research/view/all": permissions.PERM_VIEW_RESEARCH,
        "/research/view/{research_id}": permissions.PERM_VIEW_RESEARCH,
        "/research/members/{research_id}": permissions.PERM_VIEW_RESEARCH,
        "/research.deliverables/view/research/{research_id}": permissions.PERM_VIEW_RESEARCH,
        "/research.deliverables/view/{deliverable_id}": permissions.PERM_VIEW_RESEARCH,
        "/research.deliverables/view/{deliverable_id}/assignees": permissions.PERM_VIEW_RESEARCH,
        "/research/literature/view": permissions.PERM_VIEW_RESEARCH,
        "/research/literature/view/project/{research_project_id}": permissions.PERM_VIEW_RESEARCH,
        "/research/literature/view/deliverable/{deliverable_id}": permissions.PERM_VIEW_RESEARCH,
        "/research/literature/view/author/{author_id}": permissions.PERM_VIEW_RESEARCH,
        "/research/authors/view/name": permissions.PERM_VIEW_RESEARCH,
        "/research.experiments/view/{experiment_id}": permissions.PERM_VIEW_RESEARCH,
        "/research.experiments/view/deliverable/{deliverable_id}": permissions.PERM_VIEW_RESEARCH,
        "/research.experiments/view/research/{research_id}": permissions.PERM_VIEW_RESEARCH,
        "/research.experiments/results/view/{experiment_id}": permissions.PERM_VIEW_RESEARCH,
    },
    "POST": {
        "/audit/pii-policies/add": permissions.PERM_VIEW_AUDIT_LOGS,
        "/users/add": permissions.PERM_CREATE_USER,
        "/roles/add": permissions.PERM_CREATE_ROLE,
        "/research/add": permissions.PERM_MANAGE_RESEARCH,
        "/research/members/add": permissions.PERM_MANAGE_RESEARCH,
        "/research.deliverables/add": permissions.PERM_MANAGE_DELIVERABLES,
        "/research.deliverables/assign": permissions.PERM_MANAGE_DELIVERABLES,
        "/research/literature/add": permissions.PERM_MANAGE_LITERATURE,
        "/research/attribution/add": permissions.PERM_MANAGE_LITERATURE,
        "/research.experiments/add": permissions.PERM_MANAGE_EXPERIMENTS,
        "/research.experiments/results/add/{experiment_id}": permissions.PERM_MANAGE_EXPERIMENTS,
    },
    "PUT": {
        "/audit/pii-policies/update/{policy_id}": permissions.PERM_VIEW_AUDIT_LOGS,
        "/users/update/password": permissions.PERM_UPDATE_USER_PASSWORD,
        "/users/suspend": permissions.PERM_SUSPEND_USER,
        "/research/update": permissions.PERM_MANAGE_RESEARCH,
        "/research.deliverables/update/{deliverable_id}": permissions.PERM_MANAGE_DELIVERABLES,
        "/research/literature/update": permissions.PERM_MANAGE_LITERATURE,
        "/research/authors/update": permissions.PERM_MANAGE_LITERATURE,
        "/research.experiments/update/{experiment_id}": permissions.PERM_MANAGE_EXPERIMENTS,
        "/research.experiments/results/update/{result_id}": permissions.PERM_MANAGE_EXPERIMENTS,
    },
    "DELETE": {
        "/audit/pii-policies/delete/{policy_id}": permissions.PERM_VIEW_AUDIT_LOGS,
        "/users/remove": permissions.PERM_DELETE_USER,
        "/roles/delete/{role_id}": permissions.PERM_DELETE_ROLE,
        "/research/remove/{research_id}": permissions.PERM_MANAGE_RESEARCH,
        "/research/members/remove/{research_id}/{user_id}": permissions.PERM_MANAGE_RESEARCH,
        "/research.deliverables/delete/{deliverable_id}": permissions.PERM_MANAGE_DELIVERABLES,
        "/research.deliverables/unassign": permissions.PERM_MANAGE_DELIVERABLES,
        "/research/literature/remove": permissions.PERM_MANAGE_LITERATURE,
        "/research/authors/remove": permissions.PERM_MANAGE_LITERATURE,
        "/research/attribution/remove": permissions.PERM_MANAGE_LITERATURE,
        "/research.experiments/delete/{experiment_id}": permissions.PERM_MANAGE_EXPERIMENTS,
        "/research.experiments/results/delete/{result_id}": permissions.PERM_MANAGE_EXPERIMENTS,
    }
}

"""
/features/permission_manager.py

Implements the permission manager to manage permissions associated with a feature
"""

# TODO: Implement a config class that would get the permissions from a .env file 
# and map that here with the endpoint.
VIEW_AUDIT_LOGS = 1
MANAGE_PII_POLICIES = 2
VIEW_USERS = 3
MANAGE_USERS = 4

PERMISSION_MAPPER = {
    "GET": {
        "/audit/query-logs": VIEW_AUDIT_LOGS,
        "/audit/query-logs/{query_id}": VIEW_AUDIT_LOGS,
        "/audit/data-changes": VIEW_AUDIT_LOGS,
        "/audit/pii-policies": VIEW_AUDIT_LOGS,
        "/audit/pii-policies/{policy_id}": VIEW_AUDIT_LOGS,
        "/users/view/all": VIEW_USERS,
        "/users/view/{user_id}": VIEW_USERS,
    },
    "POST": {
        "/audit/pii-policies": MANAGE_PII_POLICIES,
        "/users/add": MANAGE_USERS,
    },
    "PUT": {
        "/audit/pii-policies/{policy_id}": MANAGE_PII_POLICIES,
        "/users/update/password": MANAGE_USERS,
        "/users/suspend": MANAGE_USERS,
    },
    "DELETE": {
        "/audit/pii-policies/{policy_id}": MANAGE_PII_POLICIES,
        "/users/remove": MANAGE_USERS,
    }
}

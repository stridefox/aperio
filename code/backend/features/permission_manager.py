"""
/features/permission_manager.py

Implements the permission manager to manage permissions associated with a feature
"""

# TODO: Implement a config class that would get the permissions from a .env file 
# and map that here with the endpoint.
VIEW_AUDIT_LOGS = 1
MANAGE_PII_POLICIES = 2

PERMISSION_MAPPER = {
    "GET": {
        "/audit/query-logs": VIEW_AUDIT_LOGS,
        "/audit/query-logs/{query_id}": VIEW_AUDIT_LOGS,
        "/audit/data-changes": VIEW_AUDIT_LOGS,
        "/audit/pii-policies": VIEW_AUDIT_LOGS,
        "/audit/pii-policies/{policy_id}": VIEW_AUDIT_LOGS,
    },
    "POST": {
        "/audit/pii-policies": MANAGE_PII_POLICIES,
    },
    "PUT": {
        "/audit/pii-policies/{policy_id}": MANAGE_PII_POLICIES,
    },
    "DELETE": {
        "/audit/pii-policies/{policy_id}": MANAGE_PII_POLICIES,
    }
}

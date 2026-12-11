/*
Stores the actual data needed for the application to function.
Load it with code/setup/setup_database.sh, which sets the @aperio_admin_* variables
(the first admin's details and argon2 password hash) before running this file.
*/

USE aperio_research_catalog;

-- Admin and Auditor roles. role_id is set explicitly so the grants below and the first admin user can refer to it.
-- created_by is NULL because the roles must exist before any user can be created.
INSERT INTO Roles (role_id, role_title, role_description, is_critical, created_by) VALUES
    (1, 'Admin', 'Full access to every endpoint of the platform.', TRUE, NULL),
    (2, 'Auditor', 'Reads the query log, data change log and PII policies.', TRUE, NULL);

-- The first admin user. Every created_by = 1 below refers to this user.
INSERT INTO Users (user_id, username, password, email, first_name, last_name, role_id) VALUES
    (1, @aperio_admin_username, @aperio_admin_password_hash, @aperio_admin_email,
     @aperio_admin_first_name, @aperio_admin_last_name, 1);

-- Load after functions/pii.sql and features/audit/sql/.
-- match_pattern only decides whether the handler runs (matched case-insensitively); the handler does the actual redaction.
INSERT INTO PIIPolicies (policy_title, policy_description, function_name, match_pattern, created_by) VALUES
    ('Credentials',
     'Full redaction: password hashes, JSON Web Tokens, and password/token/secret/api_key values.',
     'pii_redact_credentials',
     '\\$[a-z0-9-]+\\$|eyJ[A-Za-z0-9_-]+\\.|\\b(password|passwd|token|secret|api_key)\\b', 1),
    ('Social security numbers',
     'Full redaction: numbers written as 123-45-6789.',
     'pii_redact_ssns',
     '\\d{3}-\\d{2}-\\d{4}', 1),
    ('Payment card numbers',
     'Partial mask: 13-19 digit card numbers keep only their last 4 digits.',
     'pii_mask_card_numbers',
     '\\d(?:[ -]?\\d){12,18}', 1),
    ('Phone numbers',
     'Partial mask: 10 digit (optionally +1) phone numbers keep only their last 4 digits.',
     'pii_mask_phone_numbers',
     '\\d{3}\\)?[-. ]?\\d{3}[-. ]?\\d{4}', 1),
    ('Email addresses',
     'Partial mask: the local part is cut to its first character, the domain is kept.',
     'pii_mask_emails',
     '[A-Za-z0-9]@[A-Za-z0-9-]+\\.', 1),
    ('User names',
     'Partial mask: first_name, last_name and username values written as column = value keep their first character.',
     'pii_mask_user_identity',
     '\\b(first_name|last_name|username)\\b', 1),
    ('Birth dates',
     'Partial mask: dates labelled DOB, date_of_birth, birth_date, birthday or born on keep only the year.',
     'pii_mask_birth_dates',
     '\\b(d\\.?o\\.?b|date[ _]of[ _]birth|birth[ _]?date|birthday|born)', 1),
    ('IP addresses',
     'Partial mask for IPv4 (first two octets kept); full redaction for IPv6.',
     'pii_mask_ip_addresses',
     '\\d{1,3}(\\.\\d{1,3}){3}|[0-9a-f]{0,4}:[0-9a-f]{0,4}:', 1),
    ('International phone numbers',
     'Partial mask: +country-code phone numbers keep only their last 4 digits.',
     'pii_mask_intl_phone_numbers',
     '\\+[1-9]', 1);

-- Endpoint permissions.
-- permission_id is set explicitly so it matches the PERM_* values in .env (core/config.py PermissionSettings).
-- All are critical: an endpoint depends on each one, so they cannot be deleted directly.
INSERT INTO Permissions (permission_id, permission_name, permission_description, is_critical, created_by) VALUES
    (1,  'create_user',          'Create a new user. (POST /users/add)', TRUE, 1),
    (2,  'update_user_password', 'Update a user''s password. (PUT /users/update/password)', TRUE, 1),
    (3,  'suspend_user',         'Suspend a user account. (PUT /users/suspend)', TRUE, 1),
    (4,  'delete_user',          'Remove a user. (DELETE /users/remove)', TRUE, 1),
    (5,  'view_all_users',       'View every user. (GET /users/view/all)', TRUE, 1),
    (6,  'view_user',            'View a single user. (GET /users/view/{user_id})', TRUE, 1),
    (7,  'view_all_permissions', 'View every permission. (GET /permissions/view/all)', TRUE, 1),
    (8,  'create_role',          'Create a new role and assign its permissions. (POST /roles/add)', TRUE, 1),
    (9,  'view_all_roles',       'View every role and the permissions it grants. (GET /roles/view/all, GET /roles/view/{role_id})', TRUE, 1),
    (10, 'delete_role',          'Delete a role. (DELETE /roles/delete/{role_id})', TRUE, 1),
    (11, 'view_audit_logs',      'Read the query log and data change log, and manage PII policies. (/audit/...)', TRUE, 1),
    (12, 'view_research',        'View research projects, their members and deliverables. (GET /research/..., GET /research.deliverables/...)', TRUE, 1),
    (13, 'manage_research',      'Create, update and delete research projects and their members. (POST/PUT/DELETE /research/...)', TRUE, 1),
    (14, 'manage_deliverables',  'Create, update and delete deliverables and their assignees. (POST/PUT/DELETE /research.deliverables/...)', TRUE, 1),
    (15, 'manage_literature',    'Create, update and delete literature, authors and attributions. (POST/PUT/DELETE /research/literature/..., /research/authors/..., /research/attribution/...)', TRUE, 1),
    (16, 'manage_experiments',   'Create, update and delete experiments and their results, including CSV imports. (POST/PUT/DELETE /research.experiments/...)', TRUE, 1);

-- Grants the Admin role every endpoint permission above except view_audit_logs, which is the Auditor's.
INSERT INTO RolesToPermissions (role_id, permission_id, created_by) VALUES
    (1, 1,  1),
    (1, 2,  1),
    (1, 3,  1),
    (1, 4,  1),
    (1, 5,  1),
    (1, 6,  1),
    (1, 7,  1),
    (1, 8,  1),
    (1, 9,  1),
    (1, 10, 1),
    (1, 12, 1),
    (1, 13, 1),
    (1, 14, 1),
    (1, 15, 1),
    (1, 16, 1);

-- Grants the Auditor role view_audit_logs.
INSERT INTO RolesToPermissions (role_id, permission_id, created_by) VALUES
    (2, 11, 1);

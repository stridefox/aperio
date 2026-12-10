/*
Stores the actual data needed for the application to function.
*/

USE aperio_research_catalog;

-- Load after functions/pii.sql and features/audit/sql/. TODO: created_by = 1 assumes the first admin user exists.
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

-- permission_id values must match features/permission_manager.py. TODO: assumes user 1 and roles 1 (Admin) and 2 (Auditor) exist.
INSERT INTO Permissions (permission_id, permission_name, permission_description, created_by) VALUES
    (1, 'view_audit_logs', 'Read the query log, data change log and PII policies.', 1),
    (2, 'manage_pii_policies', 'Create, update and delete PII policies.', 1),
    (3, 'view_users', 'List and view user accounts.', 1),
    (4, 'manage_users', 'Add users, reset their passwords, and suspend or remove them.', 1);

INSERT INTO RolesToPermissions (role_id, permission_id, created_by) VALUES
    (2, 1, 1),
    (1, 2, 1),
    (1, 3, 1),
    (1, 4, 1);

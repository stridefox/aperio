/*
Stores the actual data needed for the application to function.
*/

USE aperio_research_catalog;

-- Load after procedures/pii.sql. TODO: created_by = 1 assumes the first admin user exists.
INSERT INTO PIIPolicies (policy_title, policy_description, procedure_name, created_by) VALUES
    ('Credentials',
     'Full redaction: password hashes, JSON Web Tokens, and password/token/secret/api_key values.',
     'pii_redact_credentials', 1),
    ('Social security numbers',
     'Full redaction: numbers written as 123-45-6789.',
     'pii_redact_ssns', 1),
    ('Payment card numbers',
     'Partial mask: 13-19 digit card numbers keep only their last 4 digits.',
     'pii_mask_card_numbers', 1),
    ('Phone numbers',
     'Partial mask: 10 digit (optionally +1) phone numbers keep only their last 4 digits.',
     'pii_mask_phone_numbers', 1),
    ('Email addresses',
     'Partial mask: the local part is cut to its first character, the domain is kept.',
     'pii_mask_emails', 1),
    ('User names',
     'Partial mask: first_name, last_name and username values written as column = value keep their first character.',
     'pii_mask_user_identity', 1),
    ('Birth dates',
     'Partial mask: dates labelled DOB, date_of_birth, birth_date, birthday or born on keep only the year.',
     'pii_mask_birth_dates', 1),
    ('IP addresses',
     'Partial mask for IPv4 (first two octets kept); full redaction for IPv6.',
     'pii_mask_ip_addresses', 1),
    ('International phone numbers',
     'Partial mask: +country-code phone numbers keep only their last 4 digits.',
     'pii_mask_intl_phone_numbers', 1);

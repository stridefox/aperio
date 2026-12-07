-- database/researchinfo/sql/functions/pii.sql
-- PII handler functions (the functions named in PIIPolicies.function_name) and the dispatcher that calls them by name.
-- A new handler must also be added to the CASE in pii_apply_handler (MySQL cannot call a function by a name held in a column).

USE aperio_research_catalog;

DELIMITER $$

CREATE FUNCTION pii_mask_emails(p_text TEXT)
RETURNS TEXT
DETERMINISTIC NO SQL
COMMENT "Feature: Logs | Partial mask: jane.doe@example.com becomes j***@example.com."
BEGIN
    DECLARE v_text TEXT DEFAULT p_text;
    SET v_text = REGEXP_REPLACE(v_text,
        '([A-Za-z0-9])[A-Za-z0-9._%+-]*@([A-Za-z0-9-]+(\\.[A-Za-z0-9-]+)*\\.[A-Za-z]{2,})',
        '$1***@$2');
    RETURN v_text;
END$$

CREATE FUNCTION pii_mask_card_numbers(p_text TEXT)
RETURNS TEXT
DETERMINISTIC NO SQL
COMMENT "Feature: Logs | Partial mask: 13-19 digit card numbers keep only their last 4 digits."
BEGIN
    DECLARE v_text TEXT DEFAULT p_text;
    SET v_text = REGEXP_REPLACE(v_text,
        '(?<![\\d-])\\d(?:[ -]?\\d){8,14}[ -]?(\\d{4})(?![\\d-])',
        '****-****-****-$1');
    RETURN v_text;
END$$

CREATE FUNCTION pii_mask_phone_numbers(p_text TEXT)
RETURNS TEXT
DETERMINISTIC NO SQL
COMMENT "Feature: Logs | Partial mask: (617) 555-1234 becomes ***-***-1234."
BEGIN
    DECLARE v_text TEXT DEFAULT p_text;
    SET v_text = REGEXP_REPLACE(v_text,
        '(?<![\\d-])(?:\\+?1[-. ]?)?\\(?\\d{3}\\)?[-. ]?\\d{3}[-. ]?(\\d{4})(?![\\d-])',
        '***-***-$1');
    RETURN v_text;
END$$

CREATE FUNCTION pii_redact_ssns(p_text TEXT)
RETURNS TEXT
DETERMINISTIC NO SQL
COMMENT "Feature: Logs | Full redaction: social security numbers (123-45-6789) become [REDACTED]."
BEGIN
    DECLARE v_text TEXT DEFAULT p_text;
    SET v_text = REGEXP_REPLACE(v_text,
        '(?<![\\d-])\\d{3}-\\d{2}-\\d{4}(?![\\d-])',
        '[REDACTED]');
    RETURN v_text;
END$$

CREATE FUNCTION pii_redact_credentials(p_text TEXT)
RETURNS TEXT
DETERMINISTIC NO SQL
COMMENT "Feature: Logs | Full redaction: password hashes, JWTs, and password/token/secret values become [REDACTED]."
BEGIN
    DECLARE v_text TEXT DEFAULT p_text;
    SET v_text = REGEXP_REPLACE(v_text, '\\$[a-z0-9-]+\\$[^\\s''"]+', '[REDACTED]');
    SET v_text = REGEXP_REPLACE(v_text,
        'eyJ[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+', '[REDACTED]');
    SET v_text = REGEXP_REPLACE(v_text,
        '\\b(password|passwd|token|secret|api_key)(\\s*=\\s*)''[^'']*''',
        '$1$2''[REDACTED]''');
    SET v_text = REGEXP_REPLACE(v_text,
        '\\b(password|passwd|token|secret|api_key)(\\s*=\\s*)"[^"]*"',
        '$1$2"[REDACTED]"');
    SET v_text = REGEXP_REPLACE(v_text,
        '("(password|passwd|token|secret|api_key)"\\s*:\\s*)"[^"]*"',
        '$1"[REDACTED]"');
    RETURN v_text;
END$$

CREATE FUNCTION pii_mask_user_identity(p_text TEXT)
RETURNS TEXT
DETERMINISTIC NO SQL
COMMENT "Feature: Logs | Partial mask: first_name/last_name/username values keep their first character ('Jane' becomes 'J***')."
BEGIN
    DECLARE v_text TEXT DEFAULT p_text;
    SET v_text = REGEXP_REPLACE(v_text,
        '\\b(first_name|last_name|username)(`?\\s*(?:=|<>|!=|LIKE)\\s*)''([^''\\\\])(?:[^''\\\\]|''''|\\\\.)*''',
        '$1$2''$3***''', 1, 0, 'i');
    SET v_text = REGEXP_REPLACE(v_text,
        '\\b(first_name|last_name|username)(`?\\s*(?:=|<>|!=|LIKE)\\s*)"([^"\\\\])(?:[^"\\\\]|""|\\\\.)*"',
        '$1$2"$3***"', 1, 0, 'i');
    SET v_text = REGEXP_REPLACE(v_text,
        '("(?:first_name|last_name|username)"\\s*:\\s*")([^"\\\\])(?:[^"\\\\]|\\\\.)*"',
        '$1$2***"', 1, 0, 'i');
    RETURN v_text;
END$$

CREATE FUNCTION pii_mask_birth_dates(p_text TEXT)
RETURNS TEXT
DETERMINISTIC NO SQL
COMMENT "Feature: Logs | Partial mask: labelled birth dates keep only the year (DOB: 1990-04-17 becomes DOB: 1990-**-**)."
BEGIN
    DECLARE v_text TEXT DEFAULT p_text;
    SET v_text = REGEXP_REPLACE(v_text,
        '\\b(d\\.?o\\.?b\\.?|date[ _]of[ _]birth|birth[ _]?date|birthday|born(?:\\s+on)?)(["''`]?\\s*(?:[:=]|\\bis\\b)?\\s*["'']?)(\\d{4})[-/.]\\d{1,2}[-/.]\\d{1,2}(?!\\d)',
        '$1$2$3-**-**', 1, 0, 'i');
    SET v_text = REGEXP_REPLACE(v_text,
        '\\b(d\\.?o\\.?b\\.?|date[ _]of[ _]birth|birth[ _]?date|birthday|born(?:\\s+on)?)(["''`]?\\s*(?:[:=]|\\bis\\b)?\\s*["'']?)\\d{1,2}[-/.]\\d{1,2}[-/.](\\d{4})(?!\\d)',
        '$1$2**/**/$3', 1, 0, 'i');
    SET v_text = REGEXP_REPLACE(v_text,
        '\\b(d\\.?o\\.?b\\.?|date[ _]of[ _]birth|birth[ _]?date|birthday|born(?:\\s+on)?)(["''`]?\\s*(?:[:=]|\\bis\\b)?\\s*["'']?)(?:[a-z]{3,9}\\.?\\s+\\d{1,2}(?:st|nd|rd|th)?,?|\\d{1,2}(?:st|nd|rd|th)?\\s+[a-z]{3,9}\\.?,?)\\s+(\\d{4})(?!\\d)',
        '$1$2** ** $3', 1, 0, 'i');
    RETURN v_text;
END$$

CREATE FUNCTION pii_mask_ip_addresses(p_text TEXT)
RETURNS TEXT
DETERMINISTIC NO SQL
COMMENT "Feature: Logs | IPv4 partial mask (192.168.10.25 becomes 192.168.*.*); IPv6 fully redacted."
BEGIN
    DECLARE v_text TEXT DEFAULT p_text;
    SET v_text = REGEXP_REPLACE(v_text,
        '(?<![\\d.])((?:25[0-5]|2[0-4]\\d|1\\d\\d|[1-9]?\\d)\\.(?:25[0-5]|2[0-4]\\d|1\\d\\d|[1-9]?\\d))\\.(?:25[0-5]|2[0-4]\\d|1\\d\\d|[1-9]?\\d)\\.(?:25[0-5]|2[0-4]\\d|1\\d\\d|[1-9]?\\d)(?!\\.?\\d)',
        '$1.*.*');
    SET v_text = REGEXP_REPLACE(v_text,
        '(?<![\\w:])(?:(?:[0-9a-f]{1,4}:){7}[0-9a-f]{1,4}|(?:[0-9a-f]{1,4}:){1,7}:(?:[0-9a-f]{1,4}(?::[0-9a-f]{1,4}){0,6})?|::[0-9a-f]{1,4}(?::[0-9a-f]{1,4}){0,6})(?![\\w:]|\\.\\d)',
        '[REDACTED]', 1, 0, 'i');
    RETURN v_text;
END$$

CREATE FUNCTION pii_mask_intl_phone_numbers(p_text TEXT)
RETURNS TEXT
DETERMINISTIC NO SQL
COMMENT "Feature: Logs | Partial mask: +country-code numbers (8-15 digits) keep their last 4 digits (+44 20 7946 0958 becomes +***-***-0958)."
BEGIN
    DECLARE v_text TEXT DEFAULT p_text;
    SET v_text = REGEXP_REPLACE(v_text,
        '(?<![\\w+])\\+[1-9](?:[ .()-]{0,2}\\d){3,10}[ .()-]{0,2}(\\d{4})(?!\\d)',
        '+***-***-$1');
    RETURN v_text;
END$$

CREATE FUNCTION pii_apply_handler(p_function_name VARCHAR(64), p_text TEXT)
RETURNS TEXT
DETERMINISTIC NO SQL
COMMENT "Feature: Logs | Returns p_text passed through the handler function named p_function_name (unchanged if there is none)."
BEGIN
    RETURN CASE p_function_name
        WHEN 'pii_mask_emails'             THEN pii_mask_emails(p_text)
        WHEN 'pii_mask_card_numbers'       THEN pii_mask_card_numbers(p_text)
        WHEN 'pii_mask_phone_numbers'      THEN pii_mask_phone_numbers(p_text)
        WHEN 'pii_redact_ssns'             THEN pii_redact_ssns(p_text)
        WHEN 'pii_redact_credentials'      THEN pii_redact_credentials(p_text)
        WHEN 'pii_mask_user_identity'      THEN pii_mask_user_identity(p_text)
        WHEN 'pii_mask_birth_dates'        THEN pii_mask_birth_dates(p_text)
        WHEN 'pii_mask_ip_addresses'       THEN pii_mask_ip_addresses(p_text)
        WHEN 'pii_mask_intl_phone_numbers' THEN pii_mask_intl_phone_numbers(p_text)
        ELSE p_text
    END;
END$$

DELIMITER ;

-- database/researchinfo/sql/procedures/pii.sql
-- Shared stored procedures that handle PII policies (the handlers named in PIIPolicies.procedure_name).
-- New handlers must also be added to the CASE in apply_pii_policies (triggers cannot call a procedure by name).

USE aperio_research_catalog;

DELIMITER $$

CREATE PROCEDURE pii_mask_emails(INOUT p_text TEXT)
COMMENT "Feature: Logs | Partial mask: jane.doe@example.com becomes j***@example.com."
BEGIN
    SET p_text = REGEXP_REPLACE(p_text,
        '([A-Za-z0-9])[A-Za-z0-9._%+-]*@([A-Za-z0-9-]+(\\.[A-Za-z0-9-]+)*\\.[A-Za-z]{2,})',
        '$1***@$2');
END$$

CREATE PROCEDURE pii_mask_card_numbers(INOUT p_text TEXT)
COMMENT "Feature: Logs | Partial mask: 13-19 digit card numbers keep only their last 4 digits."
BEGIN
    SET p_text = REGEXP_REPLACE(p_text,
        '(?<![\\d-])\\d(?:[ -]?\\d){8,14}[ -]?(\\d{4})(?![\\d-])',
        '****-****-****-$1');
END$$

CREATE PROCEDURE pii_mask_phone_numbers(INOUT p_text TEXT)
COMMENT "Feature: Logs | Partial mask: (617) 555-1234 becomes ***-***-1234."
BEGIN
    SET p_text = REGEXP_REPLACE(p_text,
        '(?<![\\d-])(?:\\+?1[-. ]?)?\\(?\\d{3}\\)?[-. ]?\\d{3}[-. ]?(\\d{4})(?![\\d-])',
        '***-***-$1');
END$$

CREATE PROCEDURE pii_redact_ssns(INOUT p_text TEXT)
COMMENT "Feature: Logs | Full redaction: social security numbers (123-45-6789) become [REDACTED]."
BEGIN
    SET p_text = REGEXP_REPLACE(p_text,
        '(?<![\\d-])\\d{3}-\\d{2}-\\d{4}(?![\\d-])',
        '[REDACTED]');
END$$

CREATE PROCEDURE pii_redact_credentials(INOUT p_text TEXT)
COMMENT "Feature: Logs | Full redaction: password hashes, JWTs, and password/token/secret values become [REDACTED]."
BEGIN
    SET p_text = REGEXP_REPLACE(p_text, '\\$[a-z0-9-]+\\$[^\\s''"]+', '[REDACTED]');
    SET p_text = REGEXP_REPLACE(p_text,
        'eyJ[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+', '[REDACTED]');
    SET p_text = REGEXP_REPLACE(p_text,
        '\\b(password|passwd|token|secret|api_key)(\\s*=\\s*)''[^'']*''',
        '$1$2''[REDACTED]''');
    SET p_text = REGEXP_REPLACE(p_text,
        '\\b(password|passwd|token|secret|api_key)(\\s*=\\s*)"[^"]*"',
        '$1$2"[REDACTED]"');
    SET p_text = REGEXP_REPLACE(p_text,
        '("(password|passwd|token|secret|api_key)"\\s*:\\s*)"[^"]*"',
        '$1"[REDACTED]"');
END$$

CREATE PROCEDURE pii_mask_user_identity(INOUT p_text TEXT)
COMMENT "Feature: Logs | Partial mask: first_name/last_name/username values keep their first character ('Jane' becomes 'J***')."
BEGIN
    SET p_text = REGEXP_REPLACE(p_text,
        '\\b(first_name|last_name|username)(`?\\s*(?:=|<>|!=|LIKE)\\s*)''([^''\\\\])(?:[^''\\\\]|''''|\\\\.)*''',
        '$1$2''$3***''', 1, 0, 'i');
    SET p_text = REGEXP_REPLACE(p_text,
        '\\b(first_name|last_name|username)(`?\\s*(?:=|<>|!=|LIKE)\\s*)"([^"\\\\])(?:[^"\\\\]|""|\\\\.)*"',
        '$1$2"$3***"', 1, 0, 'i');
    SET p_text = REGEXP_REPLACE(p_text,
        '("(?:first_name|last_name|username)"\\s*:\\s*")([^"\\\\])(?:[^"\\\\]|\\\\.)*"',
        '$1$2***"', 1, 0, 'i');
END$$

CREATE PROCEDURE pii_mask_birth_dates(INOUT p_text TEXT)
COMMENT "Feature: Logs | Partial mask: labelled birth dates keep only the year (DOB: 1990-04-17 becomes DOB: 1990-**-**)."
BEGIN
    SET p_text = REGEXP_REPLACE(p_text,
        '\\b(d\\.?o\\.?b\\.?|date[ _]of[ _]birth|birth[ _]?date|birthday|born(?:\\s+on)?)(["''`]?\\s*(?:[:=]|\\bis\\b)?\\s*["'']?)(\\d{4})[-/.]\\d{1,2}[-/.]\\d{1,2}(?!\\d)',
        '$1$2$3-**-**', 1, 0, 'i');
    SET p_text = REGEXP_REPLACE(p_text,
        '\\b(d\\.?o\\.?b\\.?|date[ _]of[ _]birth|birth[ _]?date|birthday|born(?:\\s+on)?)(["''`]?\\s*(?:[:=]|\\bis\\b)?\\s*["'']?)\\d{1,2}[-/.]\\d{1,2}[-/.](\\d{4})(?!\\d)',
        '$1$2**/**/$3', 1, 0, 'i');
    SET p_text = REGEXP_REPLACE(p_text,
        '\\b(d\\.?o\\.?b\\.?|date[ _]of[ _]birth|birth[ _]?date|birthday|born(?:\\s+on)?)(["''`]?\\s*(?:[:=]|\\bis\\b)?\\s*["'']?)(?:[a-z]{3,9}\\.?\\s+\\d{1,2}(?:st|nd|rd|th)?,?|\\d{1,2}(?:st|nd|rd|th)?\\s+[a-z]{3,9}\\.?,?)\\s+(\\d{4})(?!\\d)',
        '$1$2** ** $3', 1, 0, 'i');
END$$

CREATE PROCEDURE pii_mask_ip_addresses(INOUT p_text TEXT)
COMMENT "Feature: Logs | IPv4 partial mask (192.168.10.25 becomes 192.168.*.*); IPv6 fully redacted."
BEGIN
    SET p_text = REGEXP_REPLACE(p_text,
        '(?<![\\d.])((?:25[0-5]|2[0-4]\\d|1\\d\\d|[1-9]?\\d)\\.(?:25[0-5]|2[0-4]\\d|1\\d\\d|[1-9]?\\d))\\.(?:25[0-5]|2[0-4]\\d|1\\d\\d|[1-9]?\\d)\\.(?:25[0-5]|2[0-4]\\d|1\\d\\d|[1-9]?\\d)(?!\\.?\\d)',
        '$1.*.*');
    SET p_text = REGEXP_REPLACE(p_text,
        '(?<![\\w:])(?:(?:[0-9a-f]{1,4}:){7}[0-9a-f]{1,4}|(?:[0-9a-f]{1,4}:){1,7}:(?:[0-9a-f]{1,4}(?::[0-9a-f]{1,4}){0,6})?|::[0-9a-f]{1,4}(?::[0-9a-f]{1,4}){0,6})(?![\\w:]|\\.\\d)',
        '[REDACTED]', 1, 0, 'i');
END$$

CREATE PROCEDURE pii_mask_intl_phone_numbers(INOUT p_text TEXT)
COMMENT "Feature: Logs | Partial mask: +country-code numbers (8-15 digits) keep their last 4 digits (+44 20 7946 0958 becomes +***-***-0958)."
BEGIN
    SET p_text = REGEXP_REPLACE(p_text,
        '(?<![\\w+])\\+[1-9](?:[ .()-]{0,2}\\d){3,10}[ .()-]{0,2}(\\d{4})(?!\\d)',
        '+***-***-$1');
END$$

CREATE PROCEDURE apply_pii_policies(INOUT p_text TEXT, OUT p_policy_id INT)
COMMENT "Feature: Logs | Runs every PIIPolicies handler on p_text; p_policy_id is the first policy that changed it (NULL if none)."
BEGIN
    DECLARE v_done BOOLEAN DEFAULT FALSE;
    DECLARE v_policy_id INT;
    DECLARE v_procedure_name VARCHAR(64);
    DECLARE v_before TEXT;
    DECLARE policy_cursor CURSOR FOR
        SELECT policy_id, procedure_name FROM PIIPolicies ORDER BY policy_id;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done = TRUE;

    SET p_policy_id = NULL;

    IF p_text IS NOT NULL THEN
        OPEN policy_cursor;
        policy_loop: LOOP
            FETCH policy_cursor INTO v_policy_id, v_procedure_name;
            IF v_done THEN
                LEAVE policy_loop;
            END IF;

            SET v_before = p_text;
            CASE v_procedure_name
                WHEN 'pii_mask_emails'        THEN CALL pii_mask_emails(p_text);
                WHEN 'pii_mask_card_numbers'  THEN CALL pii_mask_card_numbers(p_text);
                WHEN 'pii_mask_phone_numbers' THEN CALL pii_mask_phone_numbers(p_text);
                WHEN 'pii_redact_ssns'        THEN CALL pii_redact_ssns(p_text);
                WHEN 'pii_redact_credentials' THEN CALL pii_redact_credentials(p_text);
                WHEN 'pii_mask_user_identity' THEN CALL pii_mask_user_identity(p_text);
                WHEN 'pii_mask_birth_dates'   THEN CALL pii_mask_birth_dates(p_text);
                WHEN 'pii_mask_ip_addresses'  THEN CALL pii_mask_ip_addresses(p_text);
                WHEN 'pii_mask_intl_phone_numbers' THEN CALL pii_mask_intl_phone_numbers(p_text);
                ELSE BEGIN END;
            END CASE;

            IF p_policy_id IS NULL
                AND CAST(p_text AS BINARY) <> CAST(v_before AS BINARY) THEN
                SET p_policy_id = v_policy_id;
            END IF;
        END LOOP;
        CLOSE policy_cursor;
    END IF;
END$$

DELIMITER ;

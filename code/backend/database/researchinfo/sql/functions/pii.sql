-- database/researchinfo/sql/functions/pii.sql
-- Shared SQL functions for PII redaction.

USE aperio_research_catalog;

DELIMITER $$

CREATE FUNCTION redact_pii(p_text TEXT)
RETURNS TEXT
READS SQL DATA
COMMENT "Feature: Logs | Returns p_text with every PIIPolicies handler applied (masked or redacted)."
BEGIN
    DECLARE v_text TEXT DEFAULT p_text;
    DECLARE v_policy_id INT;
    CALL apply_pii_policies(v_text, v_policy_id);
    RETURN v_text;
END$$

DELIMITER ;

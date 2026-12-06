-- features/audit/sql/triggers.sql
-- Triggers used only by the audit feature. Move a trigger to database/researchinfo/sql/triggers/ once another feature needs it.

USE aperio_research_catalog;

DELIMITER $$

-- Both triggers call validate_pii_policy, which SIGNALs if the policy already exists
-- (pii_policy_exists) and otherwise allows the row only if its handler procedure
-- exists (pii_handler_exists).

CREATE TRIGGER pii_policies_before_insert
BEFORE INSERT ON PIIPolicies
FOR EACH ROW
BEGIN
    SET NEW.policy_title = TRIM(NEW.policy_title);
    CALL validate_pii_policy(NEW.policy_title, NEW.policy_description,
                             NEW.procedure_name, NULL);
END$$

CREATE TRIGGER pii_policies_before_update
BEFORE UPDATE ON PIIPolicies
FOR EACH ROW
BEGIN
    SET NEW.policy_title = TRIM(NEW.policy_title);
    CALL validate_pii_policy(NEW.policy_title, NEW.policy_description,
                             NEW.procedure_name, OLD.policy_id);
    SET NEW.updated_at = CURRENT_TIMESTAMP;
END$$

DELIMITER ;

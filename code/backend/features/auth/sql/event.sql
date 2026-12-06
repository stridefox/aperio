/*
/features/auth/sql/event.sql

Implementation of events for auth feature
*/

USE aperio_research_catalog;

-- Check if event scheduler is enabled
SHOW VARIABLES LIKE 'event_scheduler';

-- Enable event scheduler
SET GLOBAL event_scheduler = ON;

DELIMITER $$

CREATE EVENT IF NOT EXISTS clean_invalidated_tokens
ON SCHEDULE EVERY 12 HOUR
STARTS CURRENT_TIMESTAMP
ENABLE
COMMENT "Cleans invalidated tokens older than 12 hours"
DO
BEGIN
    DELETE FROM InvalidatedTokens
    WHERE created_at < DATE_SUB(NOW(), INTERVAL 12 HOUR);
END$$

DELIMITER ;
USE aperio_research_catalog;


DELIMITER $$

CREATE TRIGGER experimentdetails_fill
BEFORE INSERT ON ExperimentDetails
BEGIN
    SET NEW.created_on = CURRENT_TIMESTAMP;
    SET NEW.created_by = CURRENT_USER();
    SET NEW.updated_on = CURRENT_TIMESTAMP;
    SET NEW.updated_by = CURRENT_USER();
    IF (validate_title(NEW.experiment_title) = FALSE) THEN
        SET NEW.experiment_title = '[Retitled Experiment] @' + CURRENT_TIMESTAMP;
    END IF;
    IF (NEW.experiment_desc IS NULL) THEN
        SET NEW.experiment_desc = 'No description provided';
    END IF;
    IF (NEW.experiment_method IS NULL) THEN
        SET NEW.experiment_method = 'No method provided';
    END IF;

END$$

CREATE TRIGGER experimentdetails_update
BEFORE UPDATE ON ExperimentDetails
BEGIN
    IF (validate_title(NEW.experiment_title) = FALSE) THEN
        SET NEW.experiment_title = '[Retitled Experiment] @' + CURRENT_TIMESTAMP;
    END IF;
    SET NEW.updated_on = CURRENT_TIMESTAMP;
    SET NEW.updated_by = CURRENT_USER();
END$$

CREATE TRIGGER experimentresults_create
BEFORE INSERT ON ExperimentResults
BEGIN
    IF (validate_metric(NEW.metric) = FALSE) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'INVALID METRIC PROVIDED.';
    END IF;
    SET NEW.created_on = CURRENT_TIMESTAMP;
    SET NEW.created_by = CURRENT_USER();
    SET NEW.updated_on = CURRENT_TIMESTAMP;
    SET NEW.updated_by = CURRENT_USER();
END$$

CREATE TRIGGER experimentresults_update
BEFORE UPDATE ON ExperimentResults
BEGIN
    IF (validate_metric(NEW.metric) = FALSE) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'INVALID METRIC PROVIDED.';
    END IF;
    SET NEW.updated_on = CURRENT_TIMESTAMP;
    SET NEW.updated_by = CURRENT_USER();
END$$


DELIMITER ;
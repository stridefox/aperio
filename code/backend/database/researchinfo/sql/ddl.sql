CREATE DATABASE IF NOT EXISTS aperio_research_catalog;

USE aperio_research_catalog;
SET FOREIGN_KEY_CHECKS = 0;

-- TODO: Revisit users/roles because of ordering issues, SET FOREIGN_KEY_CHECKS = 0; is a temporary solution to the ordering issue
-- Can we use DATETIME instead of TIMESTAMP? Would that be better?
CREATE TABLE IF NOT EXISTS Users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(30) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL, 
    email VARCHAR(50) NOT NULL UNIQUE,
    first_name VARCHAR(30) NOT NULL, 
    last_name VARCHAR(30) NOT NULL,
    user_type ENUM(
        "Human", 
        "AI Agent"
    ) NOT NULL DEFAULT "Human",
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    role_id INT NOT NULL, 
    supervisor_id INT,
    FOREIGN KEY (role_id)
        REFERENCES Roles(role_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (supervisor_id)
        REFERENCES Users(user_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by INT,
    updated_by INT,
    updated_at TIMESTAMP NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP, 
    FOREIGN KEY (created_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (updated_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) COMMENT = "Feature: User Management | Stores the credentials of individual users.";

CREATE TABLE IF NOT EXISTS Roles (
    role_id INT AUTO_INCREMENT PRIMARY KEY, 
    role_title VARCHAR(30) NOT NULL UNIQUE, 
    role_description TEXT NOT NULL,
    is_critical BOOLEAN NOT NULL DEFAULT FALSE, 
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
    created_by INT,
    updated_at TIMESTAMP NULL ON UPDATE CURRENT_TIMESTAMP, 
    updated_by INT,
    FOREIGN KEY (created_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (updated_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) COMMENT = "Feature: Role Management | Stores the information for different roles.";

CREATE TABLE IF NOT EXISTS Permissions (
    permission_id INT AUTO_INCREMENT PRIMARY KEY, 
    permission_name VARCHAR(30) NOT NULL UNIQUE,
    permission_description TEXT NOT NULL,
    is_critical BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
    created_by INT NOT NULL,
    updated_at TIMESTAMP NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
    updated_by INT,
    FOREIGN KEY (created_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE, 
    FOREIGN KEY (updated_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE 
) COMMENT = "Feature: Permission Management | Stores the permissions of the platform.";

CREATE TABLE IF NOT EXISTS RolesToPermissions (
    role_id INT NOT NULL, 
    permission_id INT NOT NULL,
    created_by INT NOT NULL, 
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by INT,
    updated_at TIMESTAMP NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) 
        REFERENCES Roles(role_id) 
        ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (permission_id)
        REFERENCES Permissions(permission_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (created_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (updated_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    PRIMARY KEY (role_id, permission_id)
) COMMENT ="Feature: Role Management | Manages different permissions of a role.";

CREATE TABLE IF NOT EXISTS Research (
    research_id INT PRIMARY KEY AUTO_INCREMENT,
    started_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expected_end_time TIMESTAMP NOT NULL,
    actual_end_time TIMESTAMP, 
    is_tentative BOOLEAN DEFAULT FALSE,
    started_by INT NOT NULL,
    project_title VARCHAR(50),
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by INT,
    updated_at TIMESTAMP NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
    description TEXT,
    FOREIGN KEY (started_by)
        REFERENCES Users(user_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (created_by)
        REFERENCES Users(user_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (updated_by)
        REFERENCES Users(user_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) COMMENT = "Feature: Research | Provides information on a research project";

CREATE TABLE IF NOT EXISTS UserToResearch (
    user_id INT NOT NULL, 
    research_id INT NOT NULL,
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by INT,
    updated_at TIMESTAMP NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (research_id)
        REFERENCES Research(research_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (created_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (updated_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    PRIMARY KEY (user_id, research_id)
) COMMENT = "Feature: Research | Provides information on the users involved in a research project";

CREATE TABLE Deliverables (
    deliverable_id INT PRIMARY KEY AUTO_INCREMENT,
    original_due TIMESTAMP NOT NULL,
    started_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completion_date TIMESTAMP,
    title VARCHAR(64) NOT NULL,
    deliverable_desc TEXT,
    completion_status enum(
        "Complete",
        "In-progress",
        "Not started", 
        "Abandoned"
    ) NOT NULL,
    notes TEXT,
    research_id INT NOT NULL,
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by INT,
    updated_at TIMESTAMP NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (updated_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (research_id) 
        REFERENCES Research(research_id)
        ON DELETE CASCADE ON UPDATE CASCADE
) COMMENT = "Feature: Research | Provides a set of deliverables for a research project.";

CREATE TABLE IF NOT EXISTS TaskAssignment (
    user_id INT NOT NULL,
    deliverable_id INT NOT NULL,
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by INT,
    updated_at TIMESTAMP NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (deliverable_id) 
        REFERENCES Deliverables(deliverable_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (created_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (updated_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    PRIMARY KEY (user_id, deliverable_id)
) COMMENT = "Feature: Research | Provides information on research tasks assigned to users";

-- TODO: Create linking table for deliverables and literatures (?)
CREATE TABLE IF NOT EXISTS Literature (
    doi VARCHAR(255) PRIMARY KEY, -- possibly create gen/spec to use ISBN as key in future
    title VARCHAR(64),
    source TEXT,
    deliverable_id INT NOT NULL,
    FOREIGN KEY (deliverable_id)
        REFERENCES Deliverables(deliverable_id)
        ON UPDATE CASCADE ON DELETE CASCADE
) COMMENT = "Feature: Research | Provides the collection of literatures used for a research task.";

CREATE TABLE IF NOT EXISTS Authors (
    author_id INT PRIMARY KEY AUTO_INCREMENT,
    first_name VARCHAR(64),
    last_name VARCHAR(64),
    profession VARCHAR(64),
    active_since INT,
    reference TEXT,
    created_by INT NOT NULL,
    updated_by INT,
    FOREIGN KEY (created_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (updated_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT check_active_year CHECK (active_since >= 1900) -- TODO: put upper year check in author insert trigger
) COMMENT = "Features: Research | Provides the author information for each literature.";

CREATE TABLE IF NOT EXISTS Attribution (
    author_id INT NOT NULL,
    literature_doi VARCHAR(255) NOT NULL,
    FOREIGN KEY (author_id)
        REFERENCES Authors(author_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (literature_doi)
        REFERENCES Literature(doi)
        ON UPDATE CASCADE ON DELETE CASCADE, 
    PRIMARY KEY (author_id, literature_doi)
) COMMENT = "Features: Research | Maps a researcher and their work.";

CREATE TABLE IF NOT EXISTS ExperimentDetails (
    experiment_id INT AUTO_INCREMENT,
    research_id INT NOT NULL,
    experiment_title VARCHAR(45),
    experiment_desc TEXT,
    experiment_method TEXT,
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by INT,
    updated_at TIMESTAMP NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (updated_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (research_id)
        REFERENCES Research(research_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    PRIMARY KEY (experiment_id, research_id) -- AUTO_INCREMENT column must come first
) COMMENT = "Feature: Research | Provides information on experiment conducted
             for a research.";

CREATE TABLE IF NOT EXISTS ExperimentResults (
    result_id INT AUTO_INCREMENT,
    experiment_id INT NOT NULL,
    research_id INT NOT NULL,
    result_value DECIMAL(10, 2), 
    metric VARCHAR(10),
    result_desc TEXT,
    FOREIGN KEY (experiment_id, research_id) 
        REFERENCES ExperimentDetails(experiment_id, research_id)
        ON DELETE CASCADE ON UPDATE CASCADE,  
    PRIMARY KEY (result_id, research_id, experiment_id)
) COMMENT = "Feature: Research | Provides the result of each experiment run";


CREATE TABLE IF NOT EXISTS PIIPolicies (
    policy_id INT PRIMARY KEY AUTO_INCREMENT,
    policy_title VARCHAR(64),
    policy_description TEXT,
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by INT,
    updated_at TIMESTAMP NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
    function_name VARCHAR(64),
    match_pattern VARCHAR(1024),
    FOREIGN KEY (created_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (updated_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) COMMENT = "Feature: Logs | Policies to handle PII.
            match_pattern is a regex for the values the policy applies to;
            text that matches it is passed to function_name, the handler
            function that returns the text redacted or masked.";

CREATE TABLE IF NOT EXISTS QueryLog (
    query_id INT PRIMARY KEY AUTO_INCREMENT,
    query_text TEXT,
    query_type ENUM (
        "CREATE",
        "UPDATE", 
        "DELETE", 
        "SELECT",
        "ROLLBACK",
        "INSERT"
    ),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
    created_by INT NOT NULL, 
    FOREIGN KEY (created_by)
        REFERENCES Users(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) COMMENT = "Feature: Logs | Each query and transaction close is 
             logged into the system, and redacted accordingly.";


CREATE TABLE IF NOT EXISTS DataChangeLog (
    old_data TEXT,
    updated_data TEXT,
    query_id INT NOT NULL,
    result_id INT NOT NULL,
    experiment_id INT NOT NULL,
    research_id INT NOT NULL,
    FOREIGN KEY (query_id)
        REFERENCES QueryLog(query_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    -- No foreign key to ExperimentResults: a cascade would delete the history without firing triggers
    INDEX (research_id, experiment_id, result_id),
    PRIMARY KEY (query_id, result_id, experiment_id, research_id)
)   COMMENT = "Feature: Logs | Logs all of the changes to data.
               Including being added or deleted. Redacted accordingly.
               The result keys are kept after the result is deleted.";

CREATE TABLE IF NOT EXISTS QueryLogPIIPolicies (
    query_id INT NOT NULL,
    policy_id INT NOT NULL,
    FOREIGN KEY (query_id)
        REFERENCES QueryLog(query_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (policy_id)
        REFERENCES PIIPolicies(policy_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    PRIMARY KEY (query_id, policy_id)
) COMMENT = "Feature: Logs | The PII policies that redacted each QueryLog entry.
             Filled by the QueryLog triggers.";

CREATE TABLE IF NOT EXISTS DataChangePIIPolicies (
    query_id INT NOT NULL,
    result_id INT NOT NULL,
    experiment_id INT NOT NULL,
    research_id INT NOT NULL,
    policy_id INT NOT NULL,
    FOREIGN KEY (query_id, result_id, experiment_id, research_id)
        REFERENCES DataChangeLog(query_id, result_id, experiment_id, research_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (policy_id)
        REFERENCES PIIPolicies(policy_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    PRIMARY KEY (query_id, result_id, experiment_id, research_id, policy_id)
) COMMENT = "Feature: Logs | The PII policies that redacted each DataChangeLog entry's
             old or updated data. Filled by the DataChangeLog triggers.";

CREATE TABLE IF NOT EXISTS InvalidatedTokens (
    invalidatedtoken_id INT AUTO_INCREMENT PRIMARY KEY,
    token VARCHAR(512) UNIQUE, -- TEXT can't be UNIQUE without a prefix length; JWTs here are ~240 chars
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) COMMENT = "Feature: Auth | Collects the invalidated tokens";

SET FOREIGN_KEY_CHECKS = 1;
-- TODO {@stridefox}: Think about adding a separate table for support tickets. 

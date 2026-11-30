CREATE TABLE IF NOT EXISTS clubs (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    city VARCHAR(120) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS employees (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    club_id BIGINT UNSIGNED NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role_name VARCHAR(120) NOT NULL,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    CONSTRAINT fk_employees_club FOREIGN KEY (club_id) REFERENCES clubs(id)
);

CREATE TABLE IF NOT EXISTS clients (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    club_id BIGINT UNSIGNED NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    visit_count INT UNSIGNED NOT NULL DEFAULT 0,
    last_visit_at DATETIME NULL,
    CONSTRAINT fk_clients_club FOREIGN KEY (club_id) REFERENCES clubs(id)
);

CREATE TABLE IF NOT EXISTS survey_criteria (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(64) NOT NULL UNIQUE,
    title VARCHAR(255) NOT NULL,
    weight DECIMAL(5,2) NOT NULL DEFAULT 1.00,
    max_score DECIMAL(5,2) NOT NULL DEFAULT 5.00,
    is_active TINYINT(1) NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS survey_responses (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    club_id BIGINT UNSIGNED NOT NULL,
    employee_id BIGINT UNSIGNED NOT NULL,
    client_id BIGINT UNSIGNED NULL,
    criterion_id BIGINT UNSIGNED NOT NULL,
    score DECIMAL(5,2) NOT NULL,
    comment TEXT NULL,
    submitted_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_emp_date (employee_id, submitted_at),
    INDEX idx_club_date (club_id, submitted_at),
    CONSTRAINT fk_resp_club FOREIGN KEY (club_id) REFERENCES clubs(id),
    CONSTRAINT fk_resp_emp FOREIGN KEY (employee_id) REFERENCES employees(id),
    CONSTRAINT fk_resp_client FOREIGN KEY (client_id) REFERENCES clients(id),
    CONSTRAINT fk_resp_crit FOREIGN KEY (criterion_id) REFERENCES survey_criteria(id)
);

CREATE TABLE IF NOT EXISTS employee_competency_scores (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    employee_id BIGINT UNSIGNED NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    weighted_score DECIMAL(6,2) NOT NULL,
    rating_rank INT UNSIGNED NOT NULL,
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_emp_period (employee_id, period_start, period_end),
    CONSTRAINT fk_comp_emp FOREIGN KEY (employee_id) REFERENCES employees(id)
);

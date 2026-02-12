-- =========================================
-- AI-Powered P&C Insurance Database Schema
-- =========================================

CREATE DATABASE IF NOT EXISTS insurance_db;
USE insurance_db;

-- Customers Table
CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20),
    date_of_birth DATE,
    address_line1 VARCHAR(255),
    address_line2 VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(50),
    zip_code VARCHAR(10),
    country VARCHAR(50) DEFAULT 'USA',
    customer_type ENUM('Individual', 'Business') DEFAULT 'Individual',
    credit_score INT CHECK (credit_score BETWEEN 300 AND 850),
    risk_category ENUM('Low', 'Medium', 'High', 'Very High') DEFAULT 'Medium',
    registration_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_modified DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_email (email),
    INDEX idx_customer_type (customer_type),
    INDEX idx_registration_date (registration_date)
);

-- Agents Table
CREATE TABLE agents (
    agent_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20),
    license_number VARCHAR(50) UNIQUE,
    region ENUM('Northeast', 'Southeast', 'Midwest', 'Southwest', 'West'),
    hire_date DATE,
    commission_rate DECIMAL(5,2) DEFAULT 10.00,
    performance_rating DECIMAL(3,2) CHECK (performance_rating BETWEEN 0 AND 5),
    total_policies_sold INT DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_region (region),
    INDEX idx_license (license_number)
);

-- Policies Table
CREATE TABLE policies (
    policy_id INT AUTO_INCREMENT PRIMARY KEY,
    policy_number VARCHAR(50) UNIQUE NOT NULL,
    customer_id INT NOT NULL,
    agent_id INT,
    policy_type ENUM('Auto', 'Home', 'Renters', 'Commercial Property', 'Business Liability', 'Umbrella') NOT NULL,
    issue_date DATE NOT NULL,
    effective_date DATE NOT NULL,
    expiry_date DATE NOT NULL,
    premium_amount DECIMAL(10,2) NOT NULL,
    coverage_amount DECIMAL(12,2) NOT NULL,
    deductible DECIMAL(10,2) DEFAULT 500.00,
    status ENUM('Active', 'Pending', 'Expired', 'Cancelled', 'Suspended') DEFAULT 'Pending',
    payment_frequency ENUM('Monthly', 'Quarterly', 'Semi-Annual', 'Annual') DEFAULT 'Annual',
    auto_renewal BOOLEAN DEFAULT TRUE,
    underwriting_score DECIMAL(5,2),
    risk_score DECIMAL(5,2),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_modified DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id),
    INDEX idx_policy_number (policy_number),
    INDEX idx_customer_id (customer_id),
    INDEX idx_policy_type (policy_type),
    INDEX idx_status (status),
    INDEX idx_expiry_date (expiry_date)
);

-- Auto Policy Details
CREATE TABLE auto_policy_details (
    auto_detail_id INT AUTO_INCREMENT PRIMARY KEY,
    policy_id INT UNIQUE NOT NULL,
    vehicle_make VARCHAR(50),
    vehicle_model VARCHAR(50),
    vehicle_year INT,
    vin VARCHAR(17) UNIQUE,
    vehicle_value DECIMAL(10,2),
    annual_mileage INT,
    primary_use ENUM('Personal', 'Business', 'Commute'),
    driver_license_number VARCHAR(50),
    driver_license_state VARCHAR(2),
    accidents_last_3_years INT DEFAULT 0,
    violations_last_3_years INT DEFAULT 0,
    FOREIGN KEY (policy_id) REFERENCES policies(policy_id) ON DELETE CASCADE
);

-- Home Policy Details
CREATE TABLE home_policy_details (
    home_detail_id INT AUTO_INCREMENT PRIMARY KEY,
    policy_id INT UNIQUE NOT NULL,
    property_type ENUM('Single Family', 'Condo', 'Townhouse', 'Multi-Family'),
    construction_year INT,
    square_footage INT,
    num_bedrooms INT,
    num_bathrooms INT,
    dwelling_coverage DECIMAL(10,2),
    personal_property_coverage DECIMAL(10,2),
    liability_coverage DECIMAL(10,2),
    has_security_system BOOLEAN DEFAULT FALSE,
    has_fire_alarm BOOLEAN DEFAULT FALSE,
    roof_age INT,
    FOREIGN KEY (policy_id) REFERENCES policies(policy_id) ON DELETE CASCADE
);

-- Claims Table
CREATE TABLE claims (
    claim_id INT AUTO_INCREMENT PRIMARY KEY,
    claim_number VARCHAR(50) UNIQUE NOT NULL,
    policy_id INT NOT NULL,
    customer_id INT NOT NULL,
    claim_type ENUM('Auto Accident', 'Theft', 'Fire', 'Water Damage', 'Vandalism', 
                    'Natural Disaster', 'Liability', 'Medical', 'Property Damage', 'Other') NOT NULL,
    incident_date DATE NOT NULL,
    filed_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    claim_amount DECIMAL(12,2) NOT NULL,
    approved_amount DECIMAL(12,2) DEFAULT 0.00,
    settled_amount DECIMAL(12,2) DEFAULT 0.00,
    status ENUM('Filed', 'Under Review', 'Investigating', 'Approved', 'Rejected', 
                'Settled', 'Closed', 'Appealed') DEFAULT 'Filed',
    adjuster_id INT,
    fraud_score DECIMAL(5,2) DEFAULT 0.00,
    fraud_flag BOOLEAN DEFAULT FALSE,
    priority ENUM('Low', 'Medium', 'High', 'Critical') DEFAULT 'Medium',
    description TEXT,
    settlement_date DATE,
    last_modified DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (policy_id) REFERENCES policies(policy_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (adjuster_id) REFERENCES agents(agent_id),
    INDEX idx_claim_number (claim_number),
    INDEX idx_policy_id (policy_id),
    INDEX idx_status (status),
    INDEX idx_fraud_flag (fraud_flag),
    INDEX idx_filed_date (filed_date)
);

-- Claim Documents (OCR Processing)
CREATE TABLE claim_documents (
    document_id INT AUTO_INCREMENT PRIMARY KEY,
    claim_id INT NOT NULL,
    document_type ENUM('Accident Photo', 'Police Report', 'Medical Bill', 'Repair Estimate', 
                       'Damage Photo', 'Other') NOT NULL,
    file_path VARCHAR(500),
    file_size INT,
    mime_type VARCHAR(100),
    ocr_processed BOOLEAN DEFAULT FALSE,
    ocr_extracted_text TEXT,
    ocr_confidence_score DECIMAL(5,2),
    upload_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (claim_id) REFERENCES claims(claim_id) ON DELETE CASCADE,
    INDEX idx_claim_id (claim_id),
    INDEX idx_ocr_processed (ocr_processed)
);

-- Payments Table
CREATE TABLE payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    policy_id INT NOT NULL,
    customer_id INT NOT NULL,
    payment_type ENUM('Premium', 'Claim Settlement', 'Refund') NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    payment_method ENUM('Credit Card', 'Debit Card', 'ACH', 'Check', 'Wire Transfer'),
    transaction_id VARCHAR(100) UNIQUE,
    payment_status ENUM('Pending', 'Completed', 'Failed', 'Refunded') DEFAULT 'Pending',
    payment_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (policy_id) REFERENCES policies(policy_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    INDEX idx_policy_id (policy_id),
    INDEX idx_payment_status (payment_status),
    INDEX idx_payment_date (payment_date)
);

-- Quotes Table
CREATE TABLE quotes (
    quote_id INT AUTO_INCREMENT PRIMARY KEY,
    quote_number VARCHAR(50) UNIQUE NOT NULL,
    customer_id INT,
    agent_id INT,
    policy_type ENUM('Auto', 'Home', 'Renters', 'Commercial Property', 'Business Liability', 'Umbrella') NOT NULL,
    coverage_amount DECIMAL(12,2) NOT NULL,
    deductible DECIMAL(10,2),
    quoted_premium DECIMAL(10,2) NOT NULL,
    quote_status ENUM('Draft', 'Sent', 'Accepted', 'Declined', 'Expired') DEFAULT 'Draft',
    valid_until DATE,
    created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    converted_to_policy_id INT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id),
    INDEX idx_quote_number (quote_number),
    INDEX idx_quote_status (quote_status)
);

-- Fraud Detection Log
CREATE TABLE fraud_detection_log (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    claim_id INT NOT NULL,
    detection_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    fraud_indicators JSON,
    ml_model_version VARCHAR(20),
    fraud_probability DECIMAL(5,4),
    risk_level ENUM('Low', 'Medium', 'High', 'Critical'),
    flagged_for_review BOOLEAN DEFAULT FALSE,
    reviewer_notes TEXT,
    FOREIGN KEY (claim_id) REFERENCES claims(claim_id),
    INDEX idx_claim_id (claim_id),
    INDEX idx_risk_level (risk_level)
);

-- Underwriting Rules
CREATE TABLE underwriting_rules (
    rule_id INT AUTO_INCREMENT PRIMARY KEY,
    rule_name VARCHAR(100) NOT NULL,
    policy_type ENUM('Auto', 'Home', 'Renters', 'Commercial Property', 'Business Liability', 'Umbrella'),
    condition_json JSON,
    action_type ENUM('Auto Approve', 'Manual Review', 'Decline', 'Premium Adjustment'),
    adjustment_percentage DECIMAL(5,2),
    is_active BOOLEAN DEFAULT TRUE,
    created_date DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Audit Trail
CREATE TABLE audit_trail (
    audit_id INT AUTO_INCREMENT PRIMARY KEY,
    table_name VARCHAR(100) NOT NULL,
    record_id INT NOT NULL,
    action_type ENUM('INSERT', 'UPDATE', 'DELETE') NOT NULL,
    user_id INT,
    old_values JSON,
    new_values JSON,
    ip_address VARCHAR(45),
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_table_record (table_name, record_id),
    INDEX idx_timestamp (timestamp)
);

-- Third-Party API Integration Log
CREATE TABLE api_integration_log (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    api_name VARCHAR(100) NOT NULL,
    endpoint VARCHAR(255),
    request_type VARCHAR(20),
    request_payload JSON,
    response_payload JSON,
    status_code INT,
    response_time_ms INT,
    success BOOLEAN,
    error_message TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_api_name (api_name),
    INDEX idx_timestamp (timestamp)
);

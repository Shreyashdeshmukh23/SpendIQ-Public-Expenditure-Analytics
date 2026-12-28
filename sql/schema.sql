CREATE DATABASE IF NOT EXISTS spendiq CHARACTER SET utf8mb4;
USE spendiq;
CREATE TABLE IF NOT EXISTS expenditure (
  record_id BIGINT PRIMARY KEY AUTO_INCREMENT,
  transaction_number VARCHAR(128),
  transaction_date DATE NOT NULL,
  department_family VARCHAR(255), entity VARCHAR(255),
  expense_type VARCHAR(512), expense_area VARCHAR(512),
  supplier VARCHAR(512), amount DECIMAL(19,2) NOT NULL,
  description TEXT, supplier_postcode VARCHAR(255),
  transaction_type VARCHAR(64), spend_category VARCHAR(64),
  potential_duplicate BOOLEAN, iqr_anomaly TINYINT, zscore_anomaly TINYINT,
  category_anomaly TINYINT NULL, isolation_anomaly TINYINT,
  isolation_score DOUBLE, methods_evaluated TINYINT, anomaly_score TINYINT,
  risk_level VARCHAR(32), final_anomaly TINYINT, anomaly_reason VARCHAR(255),
  source_file VARCHAR(255), INDEX idx_date(transaction_date),
  INDEX idx_supplier(supplier), INDEX idx_review(final_anomaly, risk_level)
) ENGINE=InnoDB;

-- Metadata schema for DBConnectors service
CREATE DATABASE IF NOT EXISTS dbconnectors_meta DEFAULT CHARACTER SET utf8mb4;
USE dbconnectors_meta;

CREATE TABLE IF NOT EXISTS connections (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(200) NOT NULL,
  db_type VARCHAR(50) NOT NULL,
  host VARCHAR(200),
  port INT,
  database_name VARCHAR(200),
  username VARCHAR(200),
  password TEXT,
  properties JSON DEFAULT NULL,
  allowed_tables JSON DEFAULT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

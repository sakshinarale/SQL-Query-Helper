-- Run ONCE in MySQL Workbench as root, AFTER sample_data.sql.
-- Lets the app change ecommerce_db and any database starting with practice_
GRANT ALL PRIVILEGES ON ecommerce_db.* TO 'sql_helper'@'localhost';
GRANT ALL PRIVILEGES ON `practice\_%`.* TO 'sql_helper'@'localhost';

CREATE DATABASE IF NOT EXISTS practice_db;

-- Needed to create triggers and functions. This is a server-wide setting.
SET PERSIST log_bin_trust_function_creators = 1;

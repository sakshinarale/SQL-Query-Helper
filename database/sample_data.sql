-- Run this whole file once in MySQL Workbench (as root)
DROP DATABASE IF EXISTS ecommerce_db;
CREATE DATABASE ecommerce_db;
USE ecommerce_db;

CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    city VARCHAR(50)
);

CREATE TABLE products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    price DECIMAL(10,2) NOT NULL
);

CREATE TABLE orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    order_date DATE NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

INSERT INTO customers (customer_name, city) VALUES
('Rahul Sharma', 'Mumbai'),
('Priya Patel', 'Ahmedabad'),
('Amit Singh', 'Delhi'),
('Neha Gupta', 'Pune'),
('Rohan Verma', 'Bengaluru'),
('Sneha Kulkarni', 'Nashik'),
('Vikas Jadhav', 'Nagpur');

INSERT INTO products (product_name, category, price) VALUES
('Laptop', 'Electronics', 55000),
('Smartphone', 'Electronics', 22000),
('Headphones', 'Accessories', 2500),
('Office Chair', 'Furniture', 7500),
('Smart Watch', 'Accessories', 5000);

-- Dates are relative to today, so 'last 40 days' always has data
INSERT INTO orders (customer_id, product_id, quantity, total_amount, order_date) VALUES
(1, 1, 1, 80000, CURDATE() - INTERVAL 5 DAY),
(1, 2, 2, 45000, CURDATE() - INTERVAL 60 DAY),
(2, 1, 1, 55000, CURDATE() - INTERVAL 12 DAY),
(2, 2, 2, 43500, CURDATE() - INTERVAL 75 DAY),
(3, 1, 1, 60000, CURDATE() - INTERVAL 20 DAY),
(3, 4, 4, 29750, CURDATE() - INTERVAL 95 DAY),
(4, 2, 3, 66200, CURDATE() - INTERVAL 33 DAY),
(4, 5, 2, 10000, CURDATE() - INTERVAL 110 DAY),
(5, 1, 1, 52300, CURDATE() - INTERVAL 38 DAY),
(5, 2, 1, 20000, CURDATE() - INTERVAL 130 DAY),
(6, 3, 6, 15000, CURDATE() - INTERVAL 8 DAY),
(6, 4, 2, 15000, CURDATE() - INTERVAL 48 DAY),
(7, 5, 3, 15000, CURDATE() - INTERVAL 2 DAY),
(7, 3, 2, 5000, CURDATE() - INTERVAL 150 DAY);

-- Read-only user for the app: it cannot change or delete data
CREATE USER IF NOT EXISTS 'sql_helper'@'localhost' IDENTIFIED BY 'Helper@123';
GRANT SELECT ON ecommerce_db.* TO 'sql_helper'@'localhost';

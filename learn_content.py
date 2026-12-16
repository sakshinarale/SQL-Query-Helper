"""Content for the Learn SQL page."""

TOPICS = {'1. Introduction & Commands': {'about': 'SQL (Structured Query Language) is used to work with '
                                         'relational databases. Command groups: **DDL** (CREATE, '
                                         'ALTER, DROP, TRUNCATE, RENAME) defines structure. '
                                         '**DML** (INSERT, UPDATE, DELETE) changes data. **DQL** '
                                         '(SELECT) reads data. **DCL** (GRANT, REVOKE) controls '
                                         'permissions. **TCL** (COMMIT, ROLLBACK, SAVEPOINT) '
                                         'controls transactions.',
                                'example': 'CREATE TABLE practice_db.students (id INT PRIMARY KEY, '
                                           'name VARCHAR(50));\n'
                                           "INSERT INTO practice_db.students VALUES (1, 'Asha');\n"
                                           'SELECT * FROM practice_db.students;',
                                'practice': ['Which group does TRUNCATE belong to?',
                                             'Create a table named courses in practice_db.']},
 '2. Data Types & Constraints': {'about': 'A **data type** says what a column can store: INT, '
                                          'DECIMAL(10,2), VARCHAR(n), CHAR(n), TEXT, DATE, '
                                          'DATETIME, BOOLEAN. A **constraint** is a rule: NOT '
                                          'NULL, UNIQUE, PRIMARY KEY, FOREIGN KEY, CHECK, DEFAULT.',
                                 'example': 'CREATE TABLE practice_db.employees (\n'
                                            '    emp_id INT AUTO_INCREMENT PRIMARY KEY,\n'
                                            '    email VARCHAR(100) NOT NULL UNIQUE,\n'
                                            '    age INT CHECK (age >= 18),\n'
                                            "    city VARCHAR(50) DEFAULT 'Pune'\n"
                                            ');',
                                 'practice': ['Create a books table with a price that must be '
                                              'above 0.',
                                              'What is the difference between CHAR and VARCHAR?']},
 '3. Keys & Operators': {'about': 'A **primary key** identifies each row (unique, not NULL). A '
                                  '**foreign key** points to a key in another table. A **candidate '
                                  'key** could be chosen as primary key; a **composite key** uses '
                                  'several columns. **Operators:** =, <>, >, <, AND, OR, NOT, '
                                  'BETWEEN, IN, LIKE, IS NULL.',
                         'example': 'SELECT * FROM ecommerce_db.products\n'
                                    'WHERE price BETWEEN 2000 AND 10000\n'
                                    "  AND category IN ('Accessories', 'Furniture');",
                         'practice': ["Find customers whose name starts with 'R'.",
                                      'Which column in orders is a foreign key?']},
 '4. Clauses': {'about': 'Order of writing: SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY, '
                         'LIMIT. **WHERE** filters rows before grouping. **HAVING** filters groups '
                         'after grouping.',
                'example': 'SELECT city, COUNT(*) AS total\n'
                           'FROM ecommerce_db.customers\n'
                           'WHERE city IS NOT NULL\n'
                           'GROUP BY city\n'
                           'HAVING COUNT(*) >= 1\n'
                           'ORDER BY total DESC\n'
                           'LIMIT 5;',
                'practice': ['Show the 3 most expensive products.',
                             'Show customers who have more than 1 order.']},
 '5. Functions': {'about': '**Aggregate:** COUNT, SUM, AVG, MIN, MAX (one value for many rows). '
                           '**Scalar:** UPPER, LOWER, LENGTH, CONCAT, ROUND, CURDATE, YEAR, MONTH, '
                           'DATE_FORMAT, COALESCE (one value per row).',
                  'example': 'SELECT COUNT(*) AS orders_count,\n'
                             '       SUM(total_amount) AS total_sales,\n'
                             '       ROUND(AVG(total_amount), 2) AS average_order\n'
                             'FROM ecommerce_db.orders;',
                  'practice': ['Show all customer names in capital letters.',
                               'Find total sales for each month.']},
 '6. Joins & Set Operators': {'about': 'A **join** combines columns from tables. INNER JOIN keeps '
                                       'matches, LEFT JOIN keeps all left rows, RIGHT JOIN keeps '
                                       'all right rows, CROSS JOIN pairs everything, a self join '
                                       'joins a table with itself. **Set operators** combine rows: '
                                       'UNION (removes duplicates), UNION ALL, INTERSECT and '
                                       'EXCEPT (MySQL 8.0.31+).',
                              'example': 'SELECT c.customer_name, o.order_id, o.total_amount\n'
                                         'FROM ecommerce_db.customers c\n'
                                         'LEFT JOIN ecommerce_db.orders o ON c.customer_id = '
                                         'o.customer_id;',
                              'practice': ['Show each order with its product name.',
                                           'Combine customer names and product names using '
                                           'UNION.']},
 '7. Subqueries': {'about': 'A **subquery** is a query inside another query. It can return one '
                            'value, a list or a table. A **correlated** subquery uses a column '
                            'from the outer query and is evaluated for its rows.',
                   'example': 'SELECT product_name, price\n'
                              'FROM ecommerce_db.products\n'
                              'WHERE price > (SELECT AVG(price) FROM ecommerce_db.products);',
                   'practice': ['Find orders above the average amount.',
                                'Find customers who bought a Laptop.']},
 '8. CTE': {'about': 'A **Common Table Expression** (WITH) is a named temporary result used by one '
                     'statement. It makes long queries readable. A **recursive** CTE refers to '
                     'itself.',
            'example': 'WITH sales AS (\n'
                       '    SELECT customer_id, SUM(total_amount) AS total\n'
                       '    FROM ecommerce_db.orders\n'
                       '    GROUP BY customer_id\n'
                       ')\n'
                       'SELECT * FROM sales WHERE total > 50000;',
            'practice': ['Use a CTE to find sales per product.',
                         'Write a recursive CTE that returns 1 to 10.']},
 '9. Views & Indexing': {'about': 'A **view** is a saved SELECT that you query like a table. An '
                                  '**index** makes searching faster but uses space and slows '
                                  'writes a little.',
                         'example': 'CREATE VIEW ecommerce_db.customer_sales AS\n'
                                    'SELECT customer_id, SUM(total_amount) AS total\n'
                                    'FROM ecommerce_db.orders\n'
                                    'GROUP BY customer_id;\n'
                                    '\n'
                                    'CREATE INDEX idx_order_date ON ecommerce_db.orders '
                                    '(order_date);',
                         'practice': ['Create a view of Electronics products.',
                                      'Use EXPLAIN on a query filtering by order_date.']},
 '10. Window Functions': {'about': 'A window function calculates across related rows **without '
                                   'merging them**. Examples: ROW_NUMBER, RANK, DENSE_RANK, LAG, '
                                   'LEAD, SUM() OVER. PARTITION BY splits rows into groups.',
                          'example': 'SELECT customer_id, total_amount,\n'
                                     '       RANK() OVER (ORDER BY total_amount DESC) AS '
                                     'amount_rank,\n'
                                     '       SUM(total_amount) OVER (PARTITION BY customer_id) AS '
                                     'customer_total\n'
                                     'FROM ecommerce_db.orders;',
                          'practice': ["Number each customer's orders by date.",
                                       'What is the difference between RANK and DENSE_RANK?']},
 '11. CASE Statements': {'about': '**CASE** gives if-then-else logic inside a query. Conditions '
                                  'are checked in order and the first true one wins.',
                         'example': 'SELECT order_id, total_amount,\n'
                                    '       CASE\n'
                                    "           WHEN total_amount >= 50000 THEN 'High'\n"
                                    "           WHEN total_amount >= 15000 THEN 'Medium'\n"
                                    "           ELSE 'Low'\n"
                                    '       END AS order_level\n'
                                    'FROM ecommerce_db.orders;',
                         'practice': ['Label products as Costly or Cheap.',
                                      'Count orders in each level.']},
 '12. Database Design & Normalization': {'about': '**Normalization** removes repeated data. '
                                                  '**1NF:** one value per cell. **2NF:** 1NF and '
                                                  'no column depends on only part of a composite '
                                                  'key. **3NF:** 2NF and no non-key column depends '
                                                  'on another non-key column. **BCNF:** every '
                                                  'determinant is a candidate key. Relationships: '
                                                  'one-to-one, one-to-many, many-to-many.',
                                         'example': '-- Instead of repeating customer details in '
                                                    'every order:\n'
                                                    '-- customers(customer_id, customer_name, '
                                                    'city)\n'
                                                    '-- orders(order_id, customer_id, order_date)\n'
                                                    'SELECT * FROM ecommerce_db.customers;',
                                         'practice': ['Draw an ER diagram for a library.',
                                                      'Which relationship exists between customers '
                                                      'and orders?']},
 '13. Procedures & Functions': {'about': 'A **stored procedure** is saved SQL run with CALL. A '
                                         '**function** returns one value and can be used inside '
                                         'SELECT. In Workbench use DELIMITER around them; in this '
                                         'app do not.',
                                'example': 'CREATE PROCEDURE ecommerce_db.orders_of(IN cid INT)\n'
                                           'BEGIN\n'
                                           '    SELECT * FROM ecommerce_db.orders WHERE '
                                           'customer_id = cid;\n'
                                           'END',
                                'practice': ['After creating it, run: CALL '
                                             'ecommerce_db.orders_of(1);',
                                             'Write a function that returns price with 18% tax.']},
 '14. Triggers': {'about': 'A **trigger** runs automatically BEFORE or AFTER an INSERT, UPDATE or '
                           'DELETE. OLD holds the previous row and NEW holds the new row.',
                  'example': 'CREATE TRIGGER ecommerce_db.check_quantity\n'
                             'BEFORE INSERT ON ecommerce_db.orders\n'
                             'FOR EACH ROW\n'
                             'BEGIN\n'
                             '    IF NEW.quantity <= 0 THEN\n'
                             "        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Quantity must be "
                             "positive';\n"
                             '    END IF;\n'
                             'END',
                  'practice': ['Try inserting an order with quantity 0.',
                               'Remove it with DROP TRIGGER ecommerce_db.check_quantity;']},
 '15. Transactions': {'about': 'A **transaction** is a group of changes that succeed or fail '
                               'together. **ACID:** Atomicity, Consistency, Isolation, Durability. '
                               'COMMIT saves, ROLLBACK undoes, SAVEPOINT marks a point to return '
                               'to. In this app, write the whole transaction in one run.',
                      'example': 'START TRANSACTION;\n'
                                 'UPDATE ecommerce_db.products SET price = price + 100 WHERE '
                                 'product_id = 1;\n'
                                 'SELECT * FROM ecommerce_db.products WHERE product_id = 1;\n'
                                 'ROLLBACK;',
                      'practice': ['Run it again with COMMIT and compare.',
                                   'Explain each ACID property with a bank example.']},
 '16. Advanced SQL': {'about': 'Useful advanced features: EXPLAIN for query plans, temporary '
                               'tables, JSON functions, recursive CTEs, and user permissions '
                               '(GRANT / REVOKE, run as an administrator).',
                      'example': 'EXPLAIN SELECT * FROM ecommerce_db.orders WHERE customer_id = 1;',
                      'practice': ['What is a temporary table?', 'Compare EXISTS and IN.']},
 '17. Data Analyst Practical Queries': {'about': 'Common analysis: top N, growth over time, '
                                                 'running totals, shares and customers with no '
                                                 'recent activity.',
                                        'example': 'SELECT order_date, total_amount,\n'
                                                   '       SUM(total_amount) OVER (ORDER BY '
                                                   'order_date, order_id) AS running_total\n'
                                                   'FROM ecommerce_db.orders\n'
                                                   'ORDER BY order_date, order_id;',
                                        'practice': ["Find each category's share of total sales.",
                                                     'Find customers with no order in the last 40 '
                                                     'days.']},
 '18. SQL Project Concepts': {'about': "This project's flow: English question, schema sent to the "
                                       'AI model, SQL generated, safety check, confirmation for '
                                       'changes, execution in MySQL, results shown with Pandas, '
                                       'summary by AI. Be ready to explain why validation and '
                                       'limited permissions matter.',
                              'example': 'SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE\n'
                                         'FROM information_schema.COLUMNS\n'
                                         "WHERE TABLE_SCHEMA = 'ecommerce_db';",
                              'practice': ['Why must AI generated SQL be checked?',
                                           'How does the app learn your table names?']}}

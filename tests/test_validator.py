import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sql_validator import validate_sql


class ValidatorTest(unittest.TestCase):
    def test_safe_queries(self):
        for sql in [
            "SELECT * FROM orders;",
            "select sum(total_amount) from orders where order_date >= curdate() - interval 40 day",
            "WITH t AS (SELECT 1 AS a) SELECT a FROM t",
            "SELECT * FROM products WHERE product_name = 'drop; delete'",
            "SELECT 1 -- note",
        ]:
            self.assertTrue(validate_sql(sql)[0], sql)

    def test_unsafe_queries(self):
        for sql in [
            "",
            "DROP TABLE orders",
            "DELETE FROM orders",
            "SELECT 1; DROP TABLE orders",
            "WITH t AS (SELECT 1) DELETE FROM orders",
            "SELECT * FROM orders INTO OUTFILE '/tmp/x'",
            "SELECT SLEEP(100)",
            "SELECT 1 /*! ; DROP TABLE orders */",
            "SELECT * FROM orders FOR UPDATE",
            "SELECT '# '; DROP TABLE orders",
            "SELECT 'abc",
        ]:
            self.assertFalse(validate_sql(sql)[0], sql)


if __name__ == "__main__":
    unittest.main()

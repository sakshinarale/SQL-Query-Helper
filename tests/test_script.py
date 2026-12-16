import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sql_validator import is_read_only, split_statements


class ScriptTest(unittest.TestCase):
    def test_split(self):
        self.assertEqual(split_statements("SELECT ';'; SELECT 2; -- end"), ["SELECT ';'", "SELECT 2"])

    def test_routine_stays_whole(self):
        sql = "DELIMITER $$\nCREATE PROCEDURE p() BEGIN SELECT 1; SELECT 2; END$$\nDELIMITER ;"
        parts = split_statements(sql)
        self.assertEqual(len(parts), 1)
        self.assertTrue(parts[0].endswith("END"), parts[0])

    def test_confirmation(self):
        for sql in ["SELECT 1", "SHOW TABLES", "DESCRIBE orders", "SELECT 1; SELECT 2"]:
            self.assertTrue(is_read_only(sql), sql)
        for sql in ["DROP TABLE a", "SELECT 1; DELETE FROM a", "UPDATE a SET b=1",
                    "CALL p()", "EXPLAIN ANALYZE DELETE FROM a", ""]:
            self.assertFalse(is_read_only(sql), sql)


if __name__ == "__main__":
    unittest.main()

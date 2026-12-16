"""Run SQL and return pandas DataFrames."""
import pandas as pd

from config import MAX_ROWS
from database import get_connection
from sql_validator import is_read_only, split_statements


def _execute(sql, database, read_only):
    """Return a list of (statement, DataFrame or None, message)."""
    statements = split_statements(sql)
    if not statements:
        raise ValueError("Query is empty.")

    conn = get_connection(database)
    results = []
    try:
        conn.autocommit = True
        cursor = conn.cursor(buffered=True)
        if read_only:
            cursor.execute("SET SESSION TRANSACTION READ ONLY")
            cursor.execute("SET SESSION max_execution_time = 10000")
        for number, statement in enumerate(statements, 1):
            try:
                cursor.execute(statement)
                while True:
                    if cursor.with_rows:
                        columns = [column[0] for column in cursor.description]
                        df = pd.DataFrame(cursor.fetchmany(MAX_ROWS), columns=columns)
                        cursor.fetchall()  # discard rows above the limit
                        results.append((statement, df, f"{len(df)} row(s)"))
                    else:
                        count = max(cursor.rowcount, 0)
                        results.append((statement, None, f"Done. {count} row(s) affected."))
                    if not cursor.nextset():
                        break
            except Exception as error:
                done = f" Statements before it ({number - 1}) already ran." if number > 1 else ""
                raise ValueError(f"Statement {number} failed: {error}{done}") from error
        return results
    finally:
        conn.close()


def run_query(sql, database=None):
    """Run read-only SQL and return the last table."""
    if not is_read_only(sql):
        raise ValueError("This query changes data. It needs confirmation.")
    tables = [df for _, df, _ in _execute(sql, database, True) if df is not None]
    return tables[-1] if tables else pd.DataFrame()


def run_script(sql, database=None):
    """Run any SQL. Call this only after the user has confirmed."""
    return _execute(sql, database, False)

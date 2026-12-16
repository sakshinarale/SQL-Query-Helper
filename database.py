"""MySQL connection and schema reading."""
import mysql.connector

from config import DB_CONFIG


SYSTEM_DATABASES = {"information_schema", "mysql", "performance_schema", "sys"}


def get_connection(database=None):
    settings = dict(DB_CONFIG)
    settings["database"] = database or DB_CONFIG["database"]
    return mysql.connector.connect(connection_timeout=5, **settings)


def list_databases():
    """Databases this MySQL user is allowed to see."""
    settings = {k: v for k, v in DB_CONFIG.items() if k != "database"}
    conn = mysql.connector.connect(connection_timeout=5, **settings)
    try:
        cursor = conn.cursor()
        cursor.execute("SHOW DATABASES")
        names = [row[0] for row in cursor.fetchall()]
        return [name for name in names if name not in SYSTEM_DATABASES]
    finally:
        conn.close()


def get_schema(database):
    """Return {table_name: [(column_name, column_type), ...]}."""
    query = """
        SELECT TABLE_NAME, COLUMN_NAME, COLUMN_TYPE, COLUMN_KEY
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = %s
        ORDER BY TABLE_NAME, ORDINAL_POSITION
    """
    conn = get_connection(database)
    try:
        cursor = conn.cursor()
        cursor.execute(query, (database,))
        schema = {}
        for row in cursor.fetchall():
            # Some connector versions return bytes instead of text
            table, column, ctype, key = [v.decode() if isinstance(v, bytes) else v for v in row]
            label = {"PRI": " PRIMARY KEY", "UNI": " UNIQUE"}.get(key, "")
            schema.setdefault(table, []).append((column, ctype + label))

        cursor.execute(
            """SELECT TABLE_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME
               FROM information_schema.KEY_COLUMN_USAGE
               WHERE TABLE_SCHEMA = %s AND REFERENCED_TABLE_NAME IS NOT NULL""",
            (database,),
        )
        links = [f"{t}.{c} -> {rt}.{rc}" for t, c, rt, rc in cursor.fetchall()]
        return schema, links
    finally:
        conn.close()


def schema_as_text(database, schema, links):
    """Format the schema so the AI model can read it."""
    lines = [f"Current database: {database}"]
    for table, columns in schema.items():
        cols = ", ".join(f"{name} {ctype}" for name, ctype in columns)
        lines.append(f"{table}({cols})")
    if links:
        lines.append("Relationships: " + "; ".join(links))
    return "\n".join(lines)

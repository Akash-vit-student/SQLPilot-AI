
import sqlite3
import time
import sqlglot

from sqlglot import exp
from contextlib import closing
from database import DB_PATH, initialize_database
from schema import ALLOWED_TABLES


MAX_ROWS = 100
MAX_QUERY_LENGTH = 10000
QUERY_TIMEOUT = 3.0

ALLOWED_FUNCTIONS = {
    "count", "sum", "avg", "min", "max",
    "round", "abs", "coalesce", "ifnull",
    "nullif", "lower", "upper", "length",
    "substr", "substring", "trim",
    "ltrim", "rtrim", "replace",
    "date", "datetime", "strftime",
    "julianday", "unixepoch", "time",
    "total", "group_concat", "like",
    "glob", "cast", "typeof", "iif",
    "row_number", "rank", "dense_rank",
    "lag", "lead"
}


class SQLSecurityError(ValueError):
    pass


def validate_sql(sql):

    if not isinstance(sql, str) or not sql.strip():
        raise SQLSecurityError("SQL query is empty.")

    if len(sql) > MAX_QUERY_LENGTH:
        raise SQLSecurityError("SQL query is too long.")

    try:
        statements = sqlglot.parse(
            sql,
            read="sqlite"
        )

    except Exception as error:
        raise SQLSecurityError(
            "Invalid SQL syntax."
        ) from error

    if len(statements) != 1:
        raise SQLSecurityError(
            "Only one SQL statement is allowed."
        )

    statement = statements[0]

    if not isinstance(statement, exp.Select):
        raise SQLSecurityError(
            "Only read-only SELECT queries are allowed."
        )

    blocked_nodes = {
        "insert", "update", "delete", "drop",
        "create", "alter", "truncate",
        "command", "pragma", "attach",
        "detach", "transaction", "commit",
        "rollback", "merge", "grant",
        "revoke", "into"
    }

    for node in statement.walk():

        if node.key.lower() in blocked_nodes:
            raise SQLSecurityError(
                f"Unsafe SQL operation: {node.key}"
            )

    cte_names = {
        cte.alias_or_name.lower()
        for cte in statement.find_all(exp.CTE)
    }

    for table in statement.find_all(exp.Table):

        table_name = table.name.lower()

        if table.db or table.catalog:
            raise SQLSecurityError(
                "External database access is not allowed."
            )

        if (
            table_name not in ALLOWED_TABLES
            and table_name not in cte_names
        ):
            raise SQLSecurityError(
                f"Table access denied: {table_name}"
            )

    for column in statement.find_all(exp.Column):

        if column.name.lower() == "email":
            raise SQLSecurityError(
                "Customer email access is restricted."
            )

    return statement.sql(dialect="sqlite")


def sqlite_authorizer(
    action, arg1, arg2, database_name, trigger_name
):

    # Allow SELECT operations
    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK

    # Validate database reads
    if action == sqlite3.SQLITE_READ:

        table = (arg1 or "").lower()
        column = (arg2 or "").lower()

        # Block unauthorized tables
        if table not in ALLOWED_TABLES:
            return sqlite3.SQLITE_DENY

        # Block restricted customer information
        if column == "email":
            return sqlite3.SQLITE_DENY

        # FIX: Allow SQLite internal table-level reads
        # Required for COUNT(*) and optimized queries
        if database_name is None and column == "":
            return sqlite3.SQLITE_OK

        # Allow normal reads from the main database
        if database_name == "main":
            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY

    # Validate SQL functions
    if action == sqlite3.SQLITE_FUNCTION:

        function_name = (arg2 or "").lower()

        if function_name in ALLOWED_FUNCTIONS:
            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY

    # Block every other database operation
    return sqlite3.SQLITE_DENY


def execute_safe_query(sql):

    validated_sql = validate_sql(sql)

    initialize_database()

    start_time = time.monotonic()

    with closing(sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True,
        timeout=2
    )) as conn:

        # Enable read-only protection
        conn.execute("PRAGMA query_only = ON")

        # Limit maximum data size
        conn.setlimit(
            sqlite3.SQLITE_LIMIT_LENGTH,
            1000000
        )

        # Limit SQL statement size
        conn.setlimit(
            sqlite3.SQLITE_LIMIT_SQL_LENGTH,
            20000
        )

        # Apply security authorization
        conn.set_authorizer(sqlite_authorizer)

        # Protect against long-running queries
        def timeout_handler():

            elapsed = time.monotonic() - start_time

            return int(elapsed > QUERY_TIMEOUT)

        conn.set_progress_handler(
            timeout_handler,
            1000
        )

        try:

            cursor = conn.execute(
                validated_sql
            )

            columns = [
                description[0]
                for description in cursor.description
            ]

            # Fetch one additional row to detect truncation
            rows = cursor.fetchmany(MAX_ROWS + 1)

            truncated = len(rows) > MAX_ROWS

            rows = rows[:MAX_ROWS]

            return {
                "sql": validated_sql,
                "columns": columns,
                "rows": [list(row) for row in rows],
                "row_count": len(rows),
                "truncated": truncated,
                "execution_time_ms": round(
                    (time.monotonic() - start_time)
                    * 1000,
                    2
                ),
                "security_status": "Passed"
            }

        except sqlite3.DatabaseError as error:

            message = str(error).lower()

            if (
                "not authorized" in message
                or "prohibited" in message
                or "authorization denied" in message
            ):
                raise SQLSecurityError(
                    "Database access denied by security policy."
                ) from error

            if "interrupted" in message:
                raise SQLSecurityError(
                    "Query exceeded the execution time limit."
                ) from error

            raise


if __name__ == "__main__":

    print("=" * 60)
    print("SQLPILOT AI - SECURITY ENGINE TEST")
    print("=" * 60)

    query = """
        SELECT
            p.product_name,
            ROUND(SUM(oi.subtotal), 2) AS total_sales
        FROM products p
        JOIN order_items oi
            ON p.product_id = oi.product_id
        JOIN orders o
            ON oi.order_id = o.order_id
        WHERE o.status = 'Completed'
        GROUP BY p.product_id, p.product_name
        ORDER BY total_sales DESC
        LIMIT 5
    """

    result = execute_safe_query(query)

    print("\nColumns:", result["columns"])

    for row in result["rows"]:
        print(row)

    print("\nRows:", result["row_count"])
    print("Execution time:", result["execution_time_ms"], "ms")
    print("Security status:", result["security_status"])

    # Additional COUNT(*) verification
    count_result = execute_safe_query(
        "SELECT COUNT(*) AS total_customers FROM customers"
    )

    print("\nTotal customers:", count_result["rows"][0][0])

    # Additional result limit verification
    limit_result = execute_safe_query(
        "SELECT order_id FROM orders"
    )

    print("Result limit:", limit_result["row_count"])
    print("Truncated:", limit_result["truncated"])

    print("\nSUCCESS: SQL safety engine working!")
    print("=" * 60)

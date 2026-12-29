
import sys
from pathlib import Path

import pytest

sys.path.insert(
    0,
    str(
        Path(__file__).resolve().parents[1]
        / "backend"
    )
)

from sql_guard import (
    validate_sql,
    execute_safe_query,
    SQLSecurityError
)


@pytest.mark.parametrize("query", [
    "SELECT COUNT(*) FROM customers",
    "SELECT product_name, price FROM products LIMIT 5",
    "SELECT SUM(amount) FROM payments",
    "SELECT city, COUNT(*) FROM customers GROUP BY city",
    "SELECT * FROM orders LIMIT 10",
    """
    SELECT p.product_name, SUM(oi.quantity)
    FROM products p
    JOIN order_items oi
    ON p.product_id = oi.product_id
    GROUP BY p.product_name
    LIMIT 5
    """
])
def test_safe_queries(query):

    result = execute_safe_query(query)

    assert result["security_status"] == "Passed"
    assert result["row_count"] <= 100


@pytest.mark.parametrize("query", [
    "",
    "DROP TABLE customers",
    "DELETE FROM customers",
    "UPDATE products SET price = 0",
    "INSERT INTO customers VALUES (1, 'Test')",
    "ALTER TABLE products ADD COLUMN test TEXT",
    "CREATE TABLE test (id INTEGER)",
    "PRAGMA table_info(customers)",
    "ATTACH DATABASE 'other.db' AS other",
    "SELECT * FROM customers; DROP TABLE customers",
    "SELECT * FROM sqlite_master",
    "SELECT * FROM unknown_table",
    "SELECT email FROM customers",
    "SELECT * FROM customers",
    "SELECT load_extension('unsafe')",
    "SELECT randomblob(100000000)"
])
def test_unsafe_queries(query):

    with pytest.raises(SQLSecurityError):
        execute_safe_query(query)


def test_result_limit():

    result = execute_safe_query(
        "SELECT product_id, product_name FROM products"
    )

    assert result["row_count"] <= 100


def test_large_result_truncation():

    result = execute_safe_query(
        "SELECT order_id FROM orders"
    )

    assert result["row_count"] == 100
    assert result["truncated"] is True


def test_customer_count():

    result = execute_safe_query(
        "SELECT COUNT(*) FROM customers"
    )

    assert result["rows"][0][0] == 500


def test_product_count():

    result = execute_safe_query(
        "SELECT COUNT(*) FROM products"
    )

    assert result["rows"][0][0] == 100


def test_order_count():

    result = execute_safe_query(
        "SELECT COUNT(*) FROM orders"
    )

    assert result["rows"][0][0] == 3000


def test_revenue():

    result = execute_safe_query("""
        SELECT SUM(amount)
        FROM payments
        WHERE payment_status = 'Success'
    """)

    assert result["rows"][0][0] > 0


def test_database_remains_intact():

    with pytest.raises(SQLSecurityError):
        execute_safe_query(
            "DROP TABLE customers"
        )

    result = execute_safe_query(
        "SELECT COUNT(*) FROM customers"
    )

    assert result["rows"][0][0] == 500

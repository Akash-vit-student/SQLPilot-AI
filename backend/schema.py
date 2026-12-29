
import sqlite3
from contextlib import closing
from database import DB_PATH, initialize_database

ALLOWED_TABLES = (
    "customers",
    "products",
    "orders",
    "order_items",
    "payments"
)


def get_database_schema():

    initialize_database()

    schema_parts = []

    with closing(sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )) as conn:

        cursor = conn.cursor()

        for table in ALLOWED_TABLES:

            columns = cursor.execute(
                f"PRAGMA table_info({table})"
            ).fetchall()

            foreign_keys = cursor.execute(
                f"PRAGMA foreign_key_list({table})"
            ).fetchall()

            lines = [f"TABLE: {table}"]

            for column in columns:

                name = column[1]
                data_type = column[2]
                primary_key = column[5]

                description = f"  - {name}: {data_type}"

                if primary_key:
                    description += " (PRIMARY KEY)"

                lines.append(description)

            for fk in foreign_keys:

                lines.append(
                    f"  - FOREIGN KEY: {fk[3]} "
                    f"references {fk[2]}({fk[4]})"
                )

            schema_parts.append("\n".join(lines))

    return "\n\n".join(schema_parts)


if __name__ == "__main__":

    print("=" * 60)
    print("SQLPILOT AI - DATABASE SCHEMA")
    print("=" * 60)

    print(get_database_schema())

    print("=" * 60)
    print("Schema extraction completed successfully!")

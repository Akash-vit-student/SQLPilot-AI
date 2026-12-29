
import sqlite3
import random
from pathlib import Path
from datetime import date, timedelta
from faker import Faker

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "business.db"

fake = Faker("en_IN")


def initialize_database():

    if DB_PATH.exists():
        print("Database already exists.")
        return DB_PATH

    random.seed(42)
    Faker.seed(42)

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            city TEXT NOT NULL,
            registration_date TEXT NOT NULL
        );

        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL CHECK(price > 0),
            stock INTEGER NOT NULL CHECK(stock >= 0)
        );

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT NOT NULL,
            total_amount REAL NOT NULL,
            FOREIGN KEY (customer_id)
                REFERENCES customers(customer_id)
        );

        CREATE TABLE order_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            unit_price REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (order_id)
                REFERENCES orders(order_id),
            FOREIGN KEY (product_id)
                REFERENCES products(product_id)
        );

        CREATE TABLE payments (
            payment_id INTEGER PRIMARY KEY,
            order_id INTEGER UNIQUE NOT NULL,
            payment_date TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            payment_status TEXT NOT NULL,
            amount REAL NOT NULL,
            FOREIGN KEY (order_id)
                REFERENCES orders(order_id)
        );

        CREATE INDEX idx_orders_customer
            ON orders(customer_id);

        CREATE INDEX idx_orders_date
            ON orders(order_date);

        CREATE INDEX idx_items_order
            ON order_items(order_id);

        CREATE INDEX idx_items_product
            ON order_items(product_id);
    """)

    cities = [
        "Chennai", "Bengaluru", "Hyderabad",
        "Mumbai", "Delhi", "Pune",
        "Coimbatore", "Kolkata", "Kochi",
        "Ahmedabad"
    ]

    # Generate 500 customers
    for customer_id in range(1, 501):

        registration_date = date(2024, 1, 1) + timedelta(
            days=random.randint(0, 365)
        )

        cursor.execute("""
            INSERT INTO customers
            VALUES (?, ?, ?, ?, ?)
        """, (
            customer_id,
            fake.name(),
            f"customer{customer_id}@example.com",
            random.choice(cities),
            registration_date.isoformat()
        ))

    # Product catalogue
    catalogue = {
        "Electronics": [
            "Laptop", "Smartphone", "Headphones",
            "Monitor", "Keyboard", "Mouse",
            "Tablet", "Smartwatch", "Speaker",
            "Power Bank"
        ],
        "Fashion": [
            "T-Shirt", "Jeans", "Jacket",
            "Shoes", "Shirt", "Watch",
            "Backpack", "Sunglasses",
            "Belt", "Wallet"
        ],
        "Home Appliances": [
            "Mixer", "Fan", "Iron",
            "Air Fryer", "Kettle", "Toaster",
            "Vacuum Cleaner", "Rice Cooker",
            "Water Purifier", "Induction Stove"
        ],
        "Sports": [
            "Cricket Bat", "Football",
            "Yoga Mat", "Dumbbell",
            "Badminton Racket", "Skipping Rope",
            "Tennis Racket", "Gym Gloves",
            "Basketball", "Resistance Band"
        ],
        "Books": [
            "Python Programming", "Data Science",
            "Machine Learning", "SQL Guide",
            "Web Development", "Business Management",
            "Finance Basics", "Artificial Intelligence",
            "Cloud Computing", "Software Engineering"
        ]
    }

    price_ranges = {
        "Electronics": (500, 75000),
        "Fashion": (299, 5000),
        "Home Appliances": (800, 25000),
        "Sports": (200, 8000),
        "Books": (150, 2000)
    }

    products = []
    product_id = 1

    # Generate 100 products
    for category, names in catalogue.items():
        for name in names:
            for variant in ["Standard", "Premium"]:

                low, high = price_ranges[category]
                price = round(random.uniform(low, high), 2)

                product = (
                    product_id,
                    f"{name} - {variant}",
                    category,
                    price,
                    random.randint(10, 500)
                )

                products.append(product)

                cursor.execute("""
                    INSERT INTO products
                    VALUES (?, ?, ?, ?, ?)
                """, product)

                product_id += 1

    # Generate 3000 orders
    for order_id in range(1, 3001):

        customer_id = random.randint(1, 500)

        order_date = date(2025, 1, 1) + timedelta(
            days=random.randint(0, 727)
        )

        status = random.choices(
            ["Completed", "Pending", "Cancelled"],
            weights=[80, 12, 8],
            k=1
        )[0]

        cursor.execute("""
            INSERT INTO orders
            VALUES (?, ?, ?, ?, ?)
        """, (
            order_id,
            customer_id,
            order_date.isoformat(),
            status,
            0
        ))

        total_amount = 0

        selected_products = random.sample(
            products, random.randint(2, 4)
        )

        for product in selected_products:

            quantity = random.randint(1, 5)
            unit_price = product[3]
            subtotal = round(quantity * unit_price, 2)

            total_amount += subtotal

            cursor.execute("""
                INSERT INTO order_items (
                    order_id, product_id,
                    quantity, unit_price, subtotal
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                order_id,
                product[0],
                quantity,
                unit_price,
                subtotal
            ))

        total_amount = round(total_amount, 2)

        cursor.execute("""
            UPDATE orders
            SET total_amount = ?
            WHERE order_id = ?
        """, (total_amount, order_id))

        payment_method = random.choice([
            "UPI",
            "Credit Card",
            "Debit Card",
            "Net Banking",
            "Cash on Delivery"
        ])

        payment_status = {
            "Completed": "Success",
            "Pending": "Pending",
            "Cancelled": "Failed"
        }[status]

        cursor.execute("""
            INSERT INTO payments
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            order_id,
            order_id,
            order_date.isoformat(),
            payment_method,
            payment_status,
            total_amount if payment_status == "Success" else 0
        ))

    conn.commit()
    conn.close()

    print("Database created successfully!")
    return DB_PATH


def verify_database():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    tables = [
        "customers",
        "products",
        "orders",
        "order_items",
        "payments"
    ]

    print("\n" + "=" * 50)
    print("SQLPILOT AI - DATABASE VERIFICATION")
    print("=" * 50)

    total_records = 0

    for table in tables:
        count = cursor.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        total_records += count
        print(f"{table:<20}: {count:,} records")

    revenue = cursor.execute("""
        SELECT SUM(amount)
        FROM payments
        WHERE payment_status = 'Success'
    """).fetchone()[0]

    integrity = cursor.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    foreign_key_errors = cursor.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    print("-" * 50)
    print(f"Total records       : {total_records:,}")
    print(f"Total revenue       : INR {revenue:,.2f}")
    print(f"Database integrity  : {integrity}")
    print(f"Foreign key errors  : {len(foreign_key_errors)}")
    print(f"Database size       : {DB_PATH.stat().st_size / 1024:.2f} KB")
    print(f"Database location   : {DB_PATH}")
    print("=" * 50)

    conn.close()


if __name__ == "__main__":
    initialize_database()
    verify_database()

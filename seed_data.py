"""
Seed script — creates dummy e-commerce data for BI Assistant demo.
Run with: docker-compose exec web python seed_data.py
"""

import os
import sys
import django
import random
from datetime import datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.db import connection

def run():
    with connection.cursor() as cursor:

        # ── Drop tables if they exist (clean slate) ──────────────
        cursor.execute("DROP TABLE IF EXISTS order_items CASCADE;")
        cursor.execute("DROP TABLE IF EXISTS orders CASCADE;")
        cursor.execute("DROP TABLE IF EXISTS products CASCADE;")
        cursor.execute("DROP TABLE IF EXISTS customers CASCADE;")

        print("Creating tables...")

        # ── Customers ─────────────────────────────────────────────
        cursor.execute("""
            CREATE TABLE customers (
                id         SERIAL PRIMARY KEY,
                name       VARCHAR(100),
                email      VARCHAR(100),
                city       VARCHAR(100),
                joined_at  DATE
            );
        """)

        # ── Products ──────────────────────────────────────────────
        cursor.execute("""
            CREATE TABLE products (
                id         SERIAL PRIMARY KEY,
                name       VARCHAR(100),
                category   VARCHAR(50),
                price      DECIMAL(10,2),
                stock      INTEGER
            );
        """)

        # ── Orders ────────────────────────────────────────────────
        cursor.execute("""
            CREATE TABLE orders (
                id          SERIAL PRIMARY KEY,
                customer_id INTEGER REFERENCES customers(id),
                status      VARCHAR(20),
                total       DECIMAL(10,2),
                created_at  TIMESTAMP
            );
        """)

        # ── Order Items ───────────────────────────────────────────
        cursor.execute("""
            CREATE TABLE order_items (
                id         SERIAL PRIMARY KEY,
                order_id   INTEGER REFERENCES orders(id),
                product_id INTEGER REFERENCES products(id),
                quantity   INTEGER,
                unit_price DECIMAL(10,2)
            );
        """)

        print("Seeding customers...")

        customers = [
            ("Alice Johnson", "alice@example.com", "New York"),
            ("Bob Smith", "bob@example.com", "Los Angeles"),
            ("Carol White", "carol@example.com", "Chicago"),
            ("David Brown", "david@example.com", "Houston"),
            ("Emma Davis", "emma@example.com", "Phoenix"),
            ("Frank Miller", "frank@example.com", "Philadelphia"),
            ("Grace Wilson", "grace@example.com", "San Antonio"),
            ("Henry Moore", "henry@example.com", "San Diego"),
            ("Iris Taylor", "iris@example.com", "Dallas"),
            ("Jack Anderson", "jack@example.com", "San Jose"),
            ("Karen Thomas", "karen@example.com", "Austin"),
            ("Liam Jackson", "liam@example.com", "Jacksonville"),
            ("Mia Harris", "mia@example.com", "Fort Worth"),
            ("Noah Martin", "noah@example.com", "Columbus"),
            ("Olivia Garcia", "olivia@example.com", "Charlotte"),
        ]

        base_date = datetime(2024, 1, 1)
        for i, (name, email, city) in enumerate(customers):
            joined = base_date + timedelta(days=random.randint(0, 180))
            cursor.execute(
                "INSERT INTO customers (name, email, city, joined_at) VALUES (%s, %s, %s, %s)",
                [name, email, city, joined.date()]
            )

        print("Seeding products...")

        products = [
            ("Laptop Pro 15",       "Electronics",   1299.99, 45),
            ("Wireless Mouse",      "Electronics",     29.99, 200),
            ("USB-C Hub",           "Electronics",     49.99, 150),
            ("Mechanical Keyboard", "Electronics",     89.99, 80),
            ("4K Monitor",          "Electronics",    399.99, 30),
            ("Office Chair",        "Furniture",      249.99, 25),
            ("Standing Desk",       "Furniture",      499.99, 15),
            ("Desk Lamp",           "Furniture",       39.99, 100),
            ("Notebook Set",        "Stationery",      12.99, 500),
            ("Pen Pack",            "Stationery",       8.99, 600),
            ("Webcam HD",           "Electronics",     79.99, 60),
            ("Headphones Pro",      "Electronics",    149.99, 55),
            ("Phone Stand",         "Accessories",     19.99, 300),
            ("Cable Organizer",     "Accessories",     14.99, 250),
            ("Laptop Bag",          "Accessories",     59.99, 90),
        ]

        for name, category, price, stock in products:
            cursor.execute(
                "INSERT INTO products (name, category, price, stock) VALUES (%s, %s, %s, %s)",
                [name, category, price, stock]
            )

        print("Seeding orders and order items...")

        statuses = ['completed', 'completed', 'completed', 'pending', 'refunded']
        now = datetime.now()

        for order_num in range(120):
            customer_id = random.randint(1, 15)
            status      = random.choice(statuses)
            days_ago    = random.randint(1, 180)
            created_at  = now - timedelta(days=days_ago)

            # pick 1-4 random products
            num_items    = random.randint(1, 4)
            product_ids  = random.sample(range(1, 16), num_items)

            # calculate total
            total = 0
            items = []
            for pid in product_ids:
                qty        = random.randint(1, 3)
                cursor.execute("SELECT price FROM products WHERE id = %s", [pid])
                price      = float(cursor.fetchone()[0])
                subtotal   = round(qty * price, 2)
                total     += subtotal
                items.append((pid, qty, price))

            # insert order
            cursor.execute(
                """INSERT INTO orders (customer_id, status, total, created_at)
                   VALUES (%s, %s, %s, %s) RETURNING id""",
                [customer_id, status, round(total, 2), created_at]
            )
            order_id = cursor.fetchone()[0]

            # insert order items
            for pid, qty, unit_price in items:
                cursor.execute(
                    """INSERT INTO order_items (order_id, product_id, quantity, unit_price)
                       VALUES (%s, %s, %s, %s)""",
                    [order_id, pid, qty, unit_price]
                )

        print("\n✅ Seed data created successfully!")
        print("   15 customers")
        print("   15 products")
        print("   120 orders")
        print("   ~300 order items")
        print("\nTry asking:")
        print("  → Who are our top 5 customers by revenue?")
        print("  → Which products sold the most this month?")
        print("  → How many orders are pending?")
        print("  → What is our total revenue this quarter?")

if __name__ == '__main__':
    run()
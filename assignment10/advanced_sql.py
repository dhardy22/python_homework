import sqlite3

try:
    with sqlite3.connect("../db/lesson.db") as conn:
        conn.execute("PRAGMA foreign_keys = 1")
        cursor = conn.cursor()

        # Task 1: Complex JOINs with aggregation
        # Total price of each of the first 5 orders
        query = """
        SELECT o.order_id, ROUND(SUM(p.price * li.quantity), 2) AS total_price
        FROM orders AS o
        JOIN line_items AS li ON o.order_id = li.order_id
        JOIN products AS p ON li.product_id = p.product_id
        GROUP BY o.order_id
        ORDER BY o.order_id
        LIMIT 5;
        """
        cursor.execute(query)
        print("Task 1: Total price of the first 5 orders")
        for row in cursor.fetchall():
            print(row)

        # Task 2: Understanding subqueries
        # Average order price for each customer
        query = """
        SELECT c.customer_name, ROUND(AVG(t.total_price), 2) AS average_total_price
        FROM customers AS c
        LEFT JOIN (
            SELECT o.customer_id AS customer_id_b, SUM(p.price * li.quantity) AS total_price
            FROM orders AS o
            JOIN line_items AS li ON o.order_id = li.order_id
            JOIN products AS p ON li.product_id = p.product_id
            GROUP BY o.order_id
        ) AS t ON c.customer_id = t.customer_id_b
        GROUP BY c.customer_id;
        """
        cursor.execute(query)
        print("\nTask 2: Average order price for each customer")
        for row in cursor.fetchall():
            print(row)

        # Task 3: An insert transaction based on data
        # Look up the ids we need
        cursor.execute("SELECT customer_id FROM customers WHERE customer_name = ?", ("Perez and Sons",))
        customer_id = cursor.fetchall()[0][0]

        cursor.execute("SELECT employee_id FROM employees WHERE first_name = ? AND last_name = ?", ("Miranda", "Harris"))
        employee_id = cursor.fetchall()[0][0]

        cursor.execute("SELECT product_id FROM products ORDER BY price ASC LIMIT 5")
        product_ids = cursor.fetchall()

        try:
            # Create the order and get its new order_id
            cursor.execute(
                "INSERT INTO orders (customer_id, employee_id, date) VALUES (?, ?, DATE('now')) RETURNING order_id",
                (customer_id, employee_id),
            )
            order_id = cursor.fetchone()[0]

            # Add 10 of each of the 5 cheapest products
            for row in product_ids:
                cursor.execute(
                    "INSERT INTO line_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
                    (order_id, row[0], 10),
                )

            conn.commit()
        except Exception as e:
            conn.rollback()
            print("Error:", e)

        # Show the new order's line items
        query = """
        SELECT li.line_item_id, li.quantity, p.product_name
        FROM line_items AS li
        JOIN products AS p ON li.product_id = p.product_id
        WHERE li.order_id = ?;
        """
        cursor.execute(query, (order_id,))
        print(f"\nTask 3: Line items for new order {order_id}")
        for row in cursor.fetchall():
            print(row)

        # Task 4: Aggregation with HAVING
        # Employees with more than 5 orders
        query = """
        SELECT e.employee_id, e.first_name, e.last_name, COUNT(o.order_id) AS order_count
        FROM employees AS e
        JOIN orders AS o ON e.employee_id = o.employee_id
        GROUP BY e.employee_id, e.first_name, e.last_name
        HAVING COUNT(o.order_id) > 5;
        """
        cursor.execute(query)
        print("\nTask 4: Employees with more than 5 orders")
        for row in cursor.fetchall():
            print(row)

    conn.close()

except sqlite3.Error as e:
    print(f"Database error: {e}")

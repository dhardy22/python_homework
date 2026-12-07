import pandas as pd
import sqlite3

# Task 5: Read data into a DataFrame

# Step 2: JOIN line_items and products, then load the result into a DataFrame
with sqlite3.connect("../db/lesson.db") as conn:
    sql_statement = """
    SELECT line_items.line_item_id, line_items.quantity, line_items.product_id,
           products.product_name, products.price
    FROM line_items
    JOIN products ON line_items.product_id = products.product_id
    """

    df = pd.read_sql_query(sql_statement, conn)
conn.close()

# Step 3: check the first 5 rows
print(df.head())

# Step 4: add a "total" column (quantity times price)
df["total"] = df["quantity"] * df["price"]
print(df.head())

# Step 5: group by product_id
summary = df.groupby("product_id").agg({
    "line_item_id": "count",
    "total": "sum",
    "product_name": "first",
})
print(summary.head())

# Step 6: sort by product name
summary = summary.sort_values("product_name")

# Step 7: write the result to a CSV in the assignment9 folder
summary.to_csv("order_summary.csv")
print("Saved order_summary.csv")

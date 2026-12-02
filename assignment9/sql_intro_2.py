
import pandas as pd
import sqlite3

# Connect to the lesson database
conn = sqlite3.connect("../db/lesson.db")

# SQL query to get product and order information
sql_statement = """
SELECT
    line_items.line_item_id,
    line_items.quantity,
    products.product_id,
    products.product_name,
    products.price
FROM line_items
JOIN products
ON line_items.product_id = products.product_id
"""

# Read SQL data into a Pandas DataFrame
df = pd.read_sql_query(sql_statement, conn)

# Print the first 5 rows
print(df.head())
# Calculate the total price for each line item
df['total'] = df['quantity'] * df['price']

# Print the first 5 rows with the total column
print("\nDataFrame with total column:")
print(df.head())

# Group data by product_id
summary = df.groupby('product_id').agg({
    'line_item_id': 'count',
    'total': 'sum',
    'product_name': 'first'
})

# Print the first 5 rows of the summary
print("\nProduct order summary:")
print(summary.head())
# Sort the summary by product name
summary = summary.sort_values(by='product_name')

print("\nProduct summary sorted by name:")
print(summary.head())
# Save the summary to a CSV file
summary.to_csv("order_summary.csv")

print("\nOrder summary saved to order_summary.csv")

# Close the database connection
conn.close()

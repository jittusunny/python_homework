
import sqlite3

# Connect to the database
conn = sqlite3.connect("../db/lesson.db")
conn.execute("PRAGMA foreign_keys = 1")

# Create a cursor
cursor = conn.cursor()

# SQL query to calculate the total price of the first 5 orders
query = """
SELECT
    orders.order_id,
    SUM(products.price * line_items.quantity) AS total_price
FROM orders
JOIN line_items
    ON orders.order_id = line_items.order_id
JOIN products
    ON line_items.product_id = products.product_id
GROUP BY orders.order_id
ORDER BY orders.order_id
LIMIT 5;
"""

# Execute the query
cursor.execute(query)

# Get the results
results = cursor.fetchall()

# Print the results
print("Total price of the first 5 orders:")

for order_id, total_price in results:
    print(f"Order ID: {order_id}, Total Price: ${total_price:.2f}")



# Task 2: Calculate the average order price for each customer

query2 = """
SELECT
    customers.customer_name,
    AVG(order_totals.total_price) AS average_total_price
FROM customers
LEFT JOIN (
    SELECT
        orders.customer_id AS customer_id_b,
        SUM(products.price * line_items.quantity) AS total_price
    FROM orders
    JOIN line_items
        ON orders.order_id = line_items.order_id
    JOIN products
        ON line_items.product_id = products.product_id
    GROUP BY orders.order_id
) AS order_totals
ON customers.customer_id = order_totals.customer_id_b
GROUP BY customers.customer_id;
"""

# Execute the second query
cursor.execute(query2)

# Get the results
results2 = cursor.fetchall()

# Print the results
print("\nAverage order price for each customer:")

for customer_name, average_total_price in results2:
    if average_total_price is not None:
        print(f"{customer_name}: ${average_total_price:.2f}")
    else:
        print(f"{customer_name}: No orders")
 
# Task 3: Create a new order for Perez and Sons

try:
    # Start the transaction
    conn.execute("BEGIN")

    # Find the customer ID
    cursor.execute("""
        SELECT customer_id
        FROM customers
        WHERE customer_name = 'Perez and Sons'
    """)
    customer_id = cursor.fetchone()[0]

    # Find the employee ID
    cursor.execute("""
        SELECT employee_id
        FROM employees
        WHERE first_name = 'Miranda'
        AND last_name = 'Harris'
    """)
    employee_id = cursor.fetchone()[0]

    # Find the 5 least expensive products
    cursor.execute("""
        SELECT product_id
        FROM products
        ORDER BY price ASC
        LIMIT 5
    """)
    product_ids = cursor.fetchall()

    # Create the new order and get its order ID
    cursor.execute("""
        INSERT INTO orders (customer_id, employee_id, date)
        VALUES (?, ?, date('now'))
        RETURNING order_id
    """, (customer_id, employee_id))

    order_id = cursor.fetchone()[0]

    # Create 5 line items, each with quantity 10
    for product in product_ids:
        product_id = product[0]

        cursor.execute("""
            INSERT INTO line_items (order_id, product_id, quantity)
            VALUES (?, ?, ?)
        """, (order_id, product_id, 10))

    # Commit the transaction
    conn.commit()

    print("\nTask 3: New order created successfully!")
    print(f"New Order ID: {order_id}")

    # Display the line items for the new order
    cursor.execute("""
        SELECT
            line_items.line_item_id,
            line_items.quantity,
            products.product_name
        FROM line_items
        JOIN products
            ON line_items.product_id = products.product_id
        WHERE line_items.order_id = ?
    """, (order_id,))

    results3 = cursor.fetchall()

    print("\nLine items in the new order:")

    for line_item_id, quantity, product_name in results3:
        print(f"Line Item ID: {line_item_id}, "
              f"Quantity: {quantity}, Product: {product_name}")

except Exception as error:
    # Undo all changes if something goes wrong
    conn.rollback()
    print("An error occurred:", error)


# Task 4: Find employees with more than 5 orders

query4 = """
SELECT
    employees.first_name,
    employees.last_name,
    employees.employee_id,
    COUNT(orders.order_id) AS order_count
FROM employees
JOIN orders
    ON employees.employee_id = orders.employee_id
GROUP BY employees.employee_id
HAVING COUNT(orders.order_id) > 5;
"""

# Execute the fourth query
cursor.execute(query4)

# Get the results
results4 = cursor.fetchall()

# Print the results
print("\nEmployees with more than 5 orders:")

for first_name, last_name, employee_id, order_count in results4:
    print(
        f"Employee ID: {employee_id}, "
        f"Name: {first_name} {last_name}, "
        f"Orders: {order_count}"
    )


# Close the database connection
conn.close()

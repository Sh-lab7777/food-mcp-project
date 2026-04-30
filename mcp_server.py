import mysql.connector
from fastmcp import FastMCP

mcp = FastMCP("Food Server")


# =========================
# DATABASE CONNECTION
# =========================
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="food_db"
    )


# =========================
# ITEMS CRUD
# =========================

@mcp.tool()
def get_items():
    """Get all food items"""

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT id, name, price FROM items WHERE deleted = 0")
    data = cursor.fetchall()

    db.close()
    return data


@mcp.tool()
def add_item(name: str, price: float):
    """Add new food item"""

    db = get_db()
    cursor = db.cursor()

    query = """
        INSERT INTO items (name, price, deleted)
        VALUES (%s, %s, 0)
    """

    cursor.execute(query, (name, price))
    db.commit()

    item_id = cursor.lastrowid
    db.close()

    return {"message": "Item added", "item_id": item_id}


@mcp.tool()
def update_item(item_id: int, name: str, price: float):
    """Update food item"""

    db = get_db()
    cursor = db.cursor()

    query = """
        UPDATE items
        SET name=%s, price=%s
        WHERE id=%s
    """

    cursor.execute(query, (name, price, item_id))
    db.commit()
    db.close()

    return {"message": "Item updated"}


@mcp.tool()
def delete_item(item_id: int):
    """Soft delete food item"""

    db = get_db()
    cursor = db.cursor()

    query = """
        UPDATE items
        SET deleted = 1
        WHERE id=%s
    """

    cursor.execute(query, (item_id,))
    db.commit()
    db.close()

    return {"message": "Item deleted"}


# =========================
# ORDERS CRUD
# =========================

@mcp.tool()
def get_orders():
    """Get all orders"""

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM orders WHERE deleted = 0")
    data = cursor.fetchall()

    db.close()
    return data


@mcp.tool()
def add_order(customer_id: int, address: str, description: str,
              date: str, payment_type: str, total: float, status: str):
    """Add new order"""

    db = get_db()
    cursor = db.cursor()

    query = """
        INSERT INTO orders
        (customer_id, address, description, date, payment_type, total, status, deleted)
        VALUES (%s,%s,%s,%s,%s,%s,%s,0)
    """

    cursor.execute(query, (
        customer_id, address, description,
        date, payment_type, total, status
    ))

    db.commit()
    order_id = cursor.lastrowid
    db.close()

    return {"message": "Order created", "order_id": order_id}


@mcp.tool()
def update_order(order_id: int, status: str, total: float):
    """Update order"""

    db = get_db()
    cursor = db.cursor()

    query = """
        UPDATE orders
        SET status=%s, total=%s
        WHERE id=%s
    """

    cursor.execute(query, (status, total, order_id))
    db.commit()
    db.close()

    return {"message": "Order updated"}


@mcp.tool()
def delete_order(order_id: int):
    """Soft delete order"""

    db = get_db()
    cursor = db.cursor()

    query = """
        UPDATE orders
        SET deleted = 1
        WHERE id=%s
    """

    cursor.execute(query, (order_id,))
    db.commit()
    db.close()

    return {"message": "Order deleted"}


# =========================
# ORDER DETAILS CRUD
# =========================

@mcp.tool()
def get_order_details(order_id: int):
    """Get order details by order id"""

    db = get_db()
    cursor = db.cursor(dictionary=True)

    query = """
        SELECT *
        FROM order_details
        WHERE order_id = %s
    """

    cursor.execute(query, (order_id,))
    data = cursor.fetchall()

    db.close()
    return data


@mcp.tool()
def add_order_detail(order_id: int, item_id: int,
                     quantity: int, price: float):
    """Add order detail"""

    db = get_db()
    cursor = db.cursor()

    query = """
        INSERT INTO order_details
        (order_id, item_id, quantity, price)
        VALUES (%s,%s,%s,%s)
    """

    cursor.execute(query, (
        order_id, item_id, quantity, price
    ))

    db.commit()
    db.close()

    return {"message": "Order detail added"}


@mcp.tool()
def update_order_detail(detail_id: int,
                        quantity: int, price: float):
    """Update order detail"""

    db = get_db()
    cursor = db.cursor()

    query = """
        UPDATE order_details
        SET quantity=%s, price=%s
        WHERE id=%s
    """

    cursor.execute(query, (
        quantity, price, detail_id
    ))

    db.commit()
    db.close()

    return {"message": "Order detail updated"}


@mcp.tool()
def delete_order_detail(detail_id: int):
    """Delete order detail"""

    db = get_db()
    cursor = db.cursor()

    query = """
        DELETE FROM order_details
        WHERE id=%s
    """

    cursor.execute(query, (detail_id,))
    db.commit()
    db.close()

    return {"message": "Order detail deleted"}


# =========================
# RUN SERVER
# =========================

if __name__ == "__main__":
    mcp.run()
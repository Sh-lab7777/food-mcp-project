import mysql.connector
from fastmcp import FastMCP
from datetime import date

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
def add_item(name: str, price: float):
    """Add a new item"""
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO items (name, price, deleted) VALUES (%s,%s,0)",
        (name, price)
    )
    db.commit()
    db.close()
    return f"✅ Item '{name}' added with price {price}"

@mcp.tool()
def get_items():
    """Get all items"""
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id,name,price FROM items WHERE deleted=0")
    data = cursor.fetchall()
    db.close()
    if not data:
        return "No items found."
    result = "\n".join([f"ID: {item['id']} | Name: {item['name']} | Price: {item['price']}" for item in data])
    return result

@mcp.tool()
def update_item(item_id: int, name: str, price: float):
    """Update an item"""
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE items SET name=%s, price=%s WHERE id=%s",
        (name, price, item_id)
    )
    db.commit()
    db.close()
    return f"✅ Item ID {item_id} updated to '{name}' with price {price}"

@mcp.tool()
def delete_item(item_id: int):
    """Soft delete an item"""
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE items SET deleted=1 WHERE id=%s",
        (item_id,)
    )
    db.commit()
    db.close()
    return f"✅ Item ID {item_id} deleted"

# =========================
# REVENUE TOOL
# =========================
@mcp.tool()
def revenue_this_month():
    today = date.today()
    first_day = today.replace(day=1)
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT SUM(total) FROM orders WHERE deleted=0 AND date >= %s",
        (first_day,)
    )
    total = cursor.fetchone()[0]
    db.close()
    return f"💰 Revenue this month: {total if total else 0}"

# =========================
# RUN MCP SERVER
# =========================
if __name__ == "__main__":
    print("Food Management MCP running! Ask questions naturally. Type Ctrl+C to quit.")
    mcp.run()
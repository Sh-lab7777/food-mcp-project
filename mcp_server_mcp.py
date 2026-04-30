import mysql.connector
from fastmcp import FastMCP

mcp = FastMCP("Food Server")


def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",   
        database="food_db"
    )


@mcp.tool()
def get_items():
    """Get all food items"""
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id, name, price FROM items WHERE deleted = 0")
    data = cursor.fetchall()
    db.close()
    return data


if __name__ == "__main__":
    mcp.run()
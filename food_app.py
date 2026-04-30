import mysql.connector
from fastmcp import FastMCP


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
def get_items():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id, name, price FROM items WHERE deleted = 0")
    data = cursor.fetchall()
    db.close()
    return data


def add_item(name, price):
    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "INSERT INTO items (name, price, deleted) VALUES (%s,%s,0)",
        (name, price)
    )

    db.commit()
    db.close()
    print("✅ Item added successfully")


def update_item(item_id, name, price):
    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "UPDATE items SET name=%s, price=%s WHERE id=%s",
        (name, price, item_id)
    )

    db.commit()
    db.close()
    print("✅ Item updated successfully")


def delete_item(item_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "UPDATE items SET deleted=1 WHERE id=%s",
        (item_id,)
    )

    db.commit()
    db.close()
    print("✅ Item deleted successfully")


# =========================
# TERMINAL MENU
# =========================
def menu():
    while True:
        print("\n--- FOOD MANAGEMENT ---")
        print("1. Add Item")
        print("2. View Items")
        print("3. Update Item")
        print("4. Delete Item")
        print("5. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            name = input("Enter item name: ")
            price = float(input("Enter price: "))
            add_item(name, price)

        elif choice == "2":
            items = get_items()
            for item in items:
                print(item)

        elif choice == "3":
            item_id = int(input("Enter item ID: "))
            name = input("Enter new name: ")
            price = float(input("Enter new price: "))
            update_item(item_id, name, price)

        elif choice == "4":
            item_id = int(input("Enter item ID: "))
            delete_item(item_id)

        elif choice == "5":
            print("Bye 👋")
            break

        else:
            print("Invalid choice")


if __name__ == "__main__":
    menu()
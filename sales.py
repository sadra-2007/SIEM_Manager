import os
import sqlite3
from datetime import datetime
from database.db import database_path


def register_sale(product_id, sale_quantity):
    connection = sqlite3.connect(database_path)

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT name, price, quantity FROM products WHERE id = ?",
            (product_id,)
        )

        product = cursor.fetchone()

        if product is None:
            return "Product not found!"

        name = product[0]
        price = product[1]
        stock = product[2]

        if sale_quantity <= 0:
            return "Invalid quantity!"

        if sale_quantity > stock:
            return "Not enough stock!"

        total_price = round(price * sale_quantity, 2)

        sale_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute(
            """
            INSERT INTO sales
            (product_id, product_name, quantity, unit_price, total_price, sale_date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (product_id, name, sale_quantity, price, total_price, sale_date)
        )

        cursor.execute(
            """
            UPDATE products
            SET quantity = quantity - ?
            WHERE id = ?
            """,
            (sale_quantity, product_id)
        )

        connection.commit()

        return "Sale registered successfully!"

    except sqlite3.Error:
        connection.rollback()
        return "Database error! Sale was not registered!"

    finally:
        connection.close()


def select_sales():
    connection = sqlite3.connect(database_path)

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id, product_name, quantity,
                   unit_price, total_price, sale_date
            FROM sales
            ORDER BY id DESC
            """
        )

        return cursor.fetchall()
    finally:
        connection.close()


def calculate_total_sales():
    connection = sqlite3.connect(database_path)

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT SUM(total_price) FROM sales")

        result = cursor.fetchone()

        if result[0] is None:
            return 0

        return result[0]
    finally:
        connection.close()


def export_sales_report():
    sales = select_sales()
    total_sales = calculate_total_sales()

    project_path = os.path.dirname(os.path.abspath(__file__))
    files_path = os.path.join(project_path, "files")

    # اگر پوشه files وجود نداشته باشد، ساخته می‌شود
    os.makedirs(files_path, exist_ok=True)

    file_path = os.path.join(files_path, "sales_report.txt")

    with open(file_path, "w", encoding="utf-8") as file:
        file.write("STORE MANAGER - SALES REPORT\n")
        file.write("=" * 50 + "\n\n")

        if len(sales) == 0:
            file.write("No sales recorded.\n")

        for sale in sales:
            file.write(f"Sale ID: {sale[0]}\n")
            file.write(f"Product: {sale[1]}\n")
            file.write(f"Quantity: {sale[2]}\n")
            file.write(f"Unit Price: {sale[3]:,.2f}\n")
            file.write(f"Total Price: {sale[4]:,.2f}\n")
            file.write(f"Date: {sale[5]}\n")
            file.write("-" * 50 + "\n")

        file.write(f"\nTotal Sales: {total_sales:,.2f}\n")

    return file_path
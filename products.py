import sqlite3
from database.db import database_path


def insert_product(name, price, quantity):
    connection = sqlite3.connect(database_path)

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO products (name, price, quantity)
            VALUES (?, ?, ?)
            """,
            (name, price, quantity)
        )

        connection.commit()
    finally:
        connection.close()


def select_products():
    connection = sqlite3.connect(database_path)

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id, name, price, quantity FROM products ORDER BY id"
        )

        return cursor.fetchall()
    finally:
        connection.close()


def update_product(product_id, name, price, quantity):
    connection = sqlite3.connect(database_path)

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE products
            SET name = ?, price = ?, quantity = ?
            WHERE id = ?
            """,
            (name, price, quantity, product_id)
        )

        connection.commit()

        # اگر محصولی با این شناسه نباشد، False برمی‌گردد
        return cursor.rowcount > 0
    finally:
        connection.close()


def delete_product(product_id):
    connection = sqlite3.connect(database_path)

    try:
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM products WHERE id = ?",
            (product_id,)
        )

        connection.commit()

        return cursor.rowcount > 0
    finally:
        connection.close()


def search_products(name):
    connection = sqlite3.connect(database_path)

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id, name, price, quantity FROM products
            WHERE name LIKE ?
            ORDER BY id
            """,
            ("%" + name + "%",)
        )

        return cursor.fetchall()
    finally:
        connection.close()
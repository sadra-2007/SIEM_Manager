import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from products import (insert_product, select_products, update_product,
                      delete_product, search_products)
from sales import (register_sale, select_sales, calculate_total_sales,
                   export_sales_report)


# ---------- رنگ‌ها و فونت‌ها ----------
SIDEBAR = "#1b2230"
BACKGROUND = "#f4f5f7"
CARD = "#ffffff"
TEXT = "#1f2430"
MUTED = "#7a8090"
ACCENT = "#9c7a45"
DANGER = "#8c3b3b"
LINE = "#dfe1e6"

FONT = ("Segoe UI", 11)
BOLD_FONT = ("Segoe UI", 11, "bold")
TITLE_FONT = ("Segoe UI Light", 24)
NUMBER_FONT = ("Segoe UI Light", 22)


# ---------- توابع کمکی ----------
def open_page(title, menu_name):
    # پاک کردن صفحه قبلی
    for widget in content.winfo_children():
        widget.destroy()

    # مشخص کردن گزینه انتخاب‌شده در نوار کناری
    for name in nav_buttons:
        nav_buttons[name].config(bg=SIDEBAR, fg="#c3c8d4")
    nav_buttons[menu_name].config(bg="#2b3447", fg="#e8c992")

    tk.Label(content, text=title, font=TITLE_FONT, bg=BACKGROUND,
             fg=TEXT).pack(anchor="w")
    tk.Frame(content, bg=ACCENT, width=48, height=2).pack(anchor="w",
                                                          pady=(4, 20))


def create_button(parent, text, command, color=SIDEBAR):
    return tk.Button(parent, text=text, command=command, font=BOLD_FONT,
                     bg=color, fg="white", activebackground="#39445c",
                     activeforeground="white", relief="flat", bd=0,
                     cursor="hand2", padx=22, pady=7,
                     highlightthickness=0)


def create_entry(parent, label):
    tk.Label(parent, text=label, font=FONT, bg=CARD,
             fg=MUTED).pack(anchor="w", pady=(10, 3))
    entry = tk.Entry(parent, width=34, font=FONT, relief="flat",
                     bg=CARD, highlightthickness=1,
                     highlightbackground=LINE, highlightcolor=ACCENT)
    entry.pack(anchor="w", ipady=6)
    return entry


def create_card():
    card = tk.Frame(content, bg=CARD, padx=30, pady=20,
                    highlightthickness=1, highlightbackground=LINE)
    card.pack(anchor="w")
    return card


def create_table(columns, height):
    # هر ستون: (شناسه، عنوان، عرض)
    frame = tk.Frame(content, bg=BACKGROUND)
    frame.pack(anchor="w")

    names = []
    for column in columns:
        names.append(column[0])

    table = ttk.Treeview(frame, columns=names, show="headings", height=height)

    for column in columns:
        table.heading(column[0], text=column[1])
        table.column(column[0], width=column[2], anchor="center")

    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
    table.config(yscrollcommand=scrollbar.set)
    table.pack(side="left")
    scrollbar.pack(side="left", fill="y")
    return table


def show_database_error(error):
    messagebox.showerror("Database Error", f"Operation failed:\n{error}")


# ---------- صفحه اصلی ----------
def show_home():
    open_page("Overview", "Overview")

    try:
        products = select_products()
        total_sales = calculate_total_sales()
    except sqlite3.Error as error:
        show_database_error(error)
        return

    stock = 0
    for product in products:
        stock = stock + product[3]

    cards = [
        ("Products", f"{len(products):,}"),
        ("Items in stock", f"{stock:,}"),
        ("Total sales", f"{total_sales:,.2f}")
    ]

    for item in cards:
        card = tk.Frame(content, bg=CARD, padx=25, pady=16,
                        highlightthickness=1, highlightbackground=LINE)
        card.pack(anchor="w", fill="x", pady=6)
        tk.Label(card, text=item[0], font=FONT, bg=CARD,
                 fg=MUTED).pack(side="left")
        tk.Label(card, text=item[1], font=NUMBER_FONT, bg=CARD,
                 fg=TEXT).pack(side="right")


# ---------- محصولات ----------
def show_products():
    open_page("Products", "Products")

    search_bar = tk.Frame(content, bg=BACKGROUND)
    search_bar.pack(anchor="w", pady=(0, 12))

    search_entry = tk.Entry(search_bar, width=32, font=FONT, relief="flat",
                            highlightthickness=1, highlightbackground=LINE,
                            highlightcolor=ACCENT)
    search_entry.pack(side="left", ipady=6)

    # کلید: ردیف جدول، مقدار: اطلاعات محصول
    rows = {}

    def fill_table(products):
        for item in table.get_children():
            table.delete(item)
        rows.clear()

        for product in products:
            item = table.insert("", tk.END, values=(
                product[0], product[1], f"{product[2]:,.2f}", product[3]))
            rows[item] = product

    def search():
        name = search_entry.get().strip()

        try:
            products = search_products(name)
        except sqlite3.Error as error:
            show_database_error(error)
            return

        fill_table(products)

        if len(products) == 0:
            messagebox.showinfo("Result", "No products found!")

    def show_all():
        search_entry.delete(0, tk.END)

        try:
            fill_table(select_products())
        except sqlite3.Error as error:
            show_database_error(error)

    def get_selected():
        selected = table.selection()

        if len(selected) == 0:
            messagebox.showwarning("Warning", "Select a product!")
            return None

        return rows[selected[0]]

    def edit_selected():
        product = get_selected()
        if product is not None:
            show_product_form(product)

    def delete_selected():
        product = get_selected()
        if product is None:
            return

        if not messagebox.askyesno("Confirm Delete", f"Delete '{product[1]}'?"):
            return

        try:
            delete_product(product[0])
        except sqlite3.Error as error:
            show_database_error(error)
            return

        show_all()

    create_button(search_bar, "Search", search).pack(side="left", padx=8)
    create_button(search_bar, "Show all", show_all, MUTED).pack(side="left")

    table = create_table([("id", "ID", 60), ("name", "Product", 280),
                          ("price", "Price", 170), ("quantity", "Stock", 100)],
                         11)

    buttons = tk.Frame(content, bg=BACKGROUND)
    buttons.pack(anchor="w", pady=15)
    create_button(buttons, "Edit", edit_selected).pack(side="left")
    create_button(buttons, "Delete", delete_selected,
                  DANGER).pack(side="left", padx=8)

    show_all()


def show_add_product():
    show_product_form(None)


def show_product_form(product):
    # اگر product برابر None باشد محصول جدید، وگرنه ویرایش است
    if product is None:
        open_page("New product", "New product")
    else:
        open_page("Edit product", "Products")

    card = create_card()
    name_entry = create_entry(card, "Product name")
    price_entry = create_entry(card, "Price")
    quantity_entry = create_entry(card, "Quantity")

    if product is not None:
        name_entry.insert(0, product[1])
        price_entry.insert(0, product[2])
        quantity_entry.insert(0, product[3])

    def save():
        name = name_entry.get().strip()

        if name == "":
            messagebox.showerror("Error", "Product name is required!")
            return

        try:
            price = float(price_entry.get())
            quantity = int(quantity_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Price must be a number and "
                                 "quantity a whole number!")
            return

        # این شرط مقدارهای nan و inf را هم رد می‌کند
        if not (0 < price <= 10**12 and 0 <= quantity <= 10**9):
            messagebox.showerror("Error", "Invalid price or quantity!")
            return

        try:
            if product is None:
                insert_product(name, price, quantity)
            else:
                update_product(product[0], name, price, quantity)
        except sqlite3.Error as error:
            show_database_error(error)
            return

        messagebox.showinfo("Success", "Product saved successfully!")

        if product is None:
            show_add_product()
        else:
            show_products()

    create_button(card, "Save product", save,
                  ACCENT).pack(anchor="w", pady=(20, 0))


# ---------- فروش ----------
def show_sale():
    open_page("New sale", "New sale")

    card = create_card()
    id_entry = create_entry(card, "Product ID")
    quantity_entry = create_entry(card, "Quantity")

    def save():
        try:
            product_id = int(id_entry.get())
            quantity = int(quantity_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter whole numbers!")
            return

        if not (0 < product_id <= 10**9 and 0 < quantity <= 10**9):
            messagebox.showerror("Error", "Invalid numbers!")
            return

        try:
            result = register_sale(product_id, quantity)
        except sqlite3.Error as error:
            show_database_error(error)
            return

        if result == "Sale registered successfully!":
            messagebox.showinfo("Success", result)
            show_sale()
        else:
            messagebox.showerror("Error", result)

    create_button(card, "Register sale", save,
                  ACCENT).pack(anchor="w", pady=(20, 0))


def save_report():
    try:
        file_path = export_sales_report()
    except (OSError, sqlite3.Error) as error:
        messagebox.showerror("Error", f"Could not save report:\n{error}")
        return

    messagebox.showinfo("Success", f"Report saved:\n{file_path}")


def show_history():
    open_page("Sales history", "Sales history")

    table = create_table([("id", "ID", 50), ("product", "Product", 170),
                          ("quantity", "Qty", 50), ("unit", "Unit price", 130),
                          ("total", "Total", 130), ("date", "Date", 140)], 11)

    try:
        sales = select_sales()
        total_sales = calculate_total_sales()
    except sqlite3.Error as error:
        show_database_error(error)
        return

    for sale in sales:
        table.insert("", tk.END, values=(
            sale[0], sale[1], sale[2], f"{sale[3]:,.2f}",
            f"{sale[4]:,.2f}", sale[5]))

    tk.Label(content, text=f"Total sales:  {total_sales:,.2f}",
             font=NUMBER_FONT, bg=BACKGROUND, fg=TEXT).pack(anchor="w", pady=10)
    create_button(content, "Export report", save_report,
                  ACCENT).pack(anchor="w")


# ---------- پنجره اصلی ----------
root = tk.Tk()
root.title("Store Manager")
root.geometry("960x620")
root.resizable(False, False)
root.config(bg=BACKGROUND)

style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", font=FONT, rowheight=28, background=CARD,
                fieldbackground=CARD, foreground=TEXT, bordercolor=LINE)
style.configure("Treeview.Heading", font=BOLD_FONT, background="#e9eaee",
                foreground=TEXT, relief="flat", padding=6)
style.map("Treeview", background=[("selected", ACCENT)],
          foreground=[("selected", "white")])

sidebar = tk.Frame(root, bg=SIDEBAR, width=210)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

tk.Label(sidebar, text="Store Manager", font=("Segoe UI Light", 16),
         bg=SIDEBAR, fg="white").pack(anchor="w", padx=20, pady=(30, 35))

content = tk.Frame(root, bg=BACKGROUND, padx=30, pady=22)
content.pack(side="left", fill="both", expand=True)

pages = [
    ("Overview", show_home),
    ("Products", show_products),
    ("New product", show_add_product),
    ("New sale", show_sale),
    ("Sales history", show_history)
]

nav_buttons = {}
menu_bar = tk.Menu(root)
page_menu = tk.Menu(menu_bar, tearoff=0)

for page in pages:
    button = tk.Button(sidebar, text=page[0], command=page[1], font=FONT,
                       anchor="w", padx=22, pady=9, relief="flat", bd=0,
                       highlightthickness=0,
                       activebackground="#39445c", activeforeground="white",
                       cursor="hand2")
    button.pack(fill="x")
    nav_buttons[page[0]] = button
    page_menu.add_command(label=page[0], command=page[1])

file_menu = tk.Menu(menu_bar, tearoff=0)
file_menu.add_command(label="Export sales report", command=save_report)
file_menu.add_separator()
file_menu.add_command(label="Exit", command=root.destroy)

menu_bar.add_cascade(label="File", menu=file_menu)
menu_bar.add_cascade(label="Go", menu=page_menu)
root.config(menu=menu_bar)

show_home()
root.mainloop()
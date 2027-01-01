import os
import sqlite3
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from analyzer import SecurityAnalyzer, project_path
from database.db import database_path
from events import RULES, SecurityEvent, select_events

SIDEBAR = "#1b2230"
BACKGROUND = "#f4f5f7"
ACCENT = "#2f6f73"
FONT = ("Segoe UI", 11)
TITLE_FONT = ("Segoe UI Light", 22)


def open_page(title):
    for widget in content.winfo_children():
        widget.destroy()
    tk.Label(content, text=title, font=TITLE_FONT,
             bg=BACKGROUND).pack(anchor="w", pady=(0, 15))


def create_button(parent, text, command):
    return tk.Button(parent, text=text, command=command, font=FONT, bg=ACCENT,
                     fg="white", relief="flat", padx=16, pady=5)


def create_table(columns, rows, height):
    table = ttk.Treeview(content, columns=columns, show="headings",
                         height=height)
    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=700 // len(columns), anchor="center")
    for row in rows:
        table.insert("", tk.END, values=row)
    table.pack(anchor="w")
    return table


def load_analyzer():
    analyzer = SecurityAnalyzer()
    analyzer.load_events()
    return analyzer


def show_dashboard():
    open_page("Dashboard")
    analyzer = load_analyzer()
    counts = analyzer.count_severity()
    alerts = analyzer.analyze_events()
    text = (f"Events: {len(analyzer.events)}     Alerts: {len(alerts)}     "
            f"High: {counts['High']}     Medium: {counts['Medium']}     "
            f"Low: {counts['Low']}")
    tk.Label(content, text=text, font=FONT, bg="white", padx=20,
             pady=15).pack(anchor="w", fill="x")
    tk.Label(content, text="Latest alerts", font=FONT,
             bg=BACKGROUND).pack(anchor="w", pady=(20, 5))
    create_table(("Event ID", "IP Address", "Alert"), alerts[::-1], 10)


def show_events():
    open_page("Security Events")
    bar = tk.Frame(content, bg=BACKGROUND)
    bar.pack(anchor="w", pady=(0, 10))
    search_entry = tk.Entry(bar, width=30, font=FONT)
    search_entry.pack(side="left", ipady=4)

    def search():
        table.delete(*table.get_children())
        for row in select_events(search_entry.get().strip()):
            table.insert("", tk.END, values=row)

    def get_selected():
        selected = table.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select an event!")
            return None
        event_id = int(table.item(selected[0])["values"][0])
        for row in select_events():
            if row[0] == event_id:
                return SecurityEvent(row[0], row[1], row[2], row[3])

    def edit():
        event = get_selected()
        if event:
            show_form(event)

    def delete():
        event = get_selected()
        if event and messagebox.askyesno("Confirm", "Delete this event?"):
            event.delete_from_database()
            search()

    create_button(bar, "Search", search).pack(side="left", padx=8)
    table = create_table(("ID", "IP Address", "Event Type", "Severity"),
                         select_events(), 12)
    buttons = tk.Frame(content, bg=BACKGROUND)
    buttons.pack(anchor="w", pady=12)
    create_button(buttons, "Edit", edit).pack(side="left")
    create_button(buttons, "Delete", delete).pack(side="left", padx=8)


def show_new_event():
    show_form(None)


def show_form(old):
    open_page("Edit Event" if old else "New Event")
    entries = []
    for label in ("IP Address", "Event Type", "Severity (empty = automatic)"):
        tk.Label(content, text=label, font=FONT,
                 bg=BACKGROUND).pack(anchor="w", pady=(8, 2))
        entry = tk.Entry(content, width=35, font=FONT)
        entry.pack(anchor="w", ipady=4)
        entries.append(entry)

    if old:
        entries[0].insert(0, old.ip_address)
        entries[1].insert(0, old.event_type)
        entries[2].insert(0, old.severity)

    def save():
        ip = entries[0].get().strip()
        event_type = entries[1].get().strip().title()
        severity = entries[2].get().strip().title()
        if severity == "":
            severity = RULES.get(event_type, "Low")

        event_id = old.event_id if old else None
        event = SecurityEvent(event_id, ip, event_type, severity)

        if not event.is_valid_ip() or event_type == "":
            messagebox.showerror("Error", "Invalid IP address or event type!")
        elif severity not in ("Low", "Medium", "High"):
            messagebox.showerror("Error", "Severity: Low, Medium or High")
        else:
            if old:
                event.update_in_database()
            else:
                event.save_to_database()
            messagebox.showinfo("Success", "Event saved!")
            show_events()

    create_button(content, "Save", save).pack(anchor="w", pady=20)
    tk.Label(content, text="Known types: " + ", ".join(RULES),
             bg=BACKGROUND, wraplength=650, justify="left").pack(anchor="w")


def show_logs():
    open_page("Collect Logs")
    tk.Label(content, text="One log per line:  IP,Event Type", font=FONT,
             bg=BACKGROUND).pack(anchor="w")
    text = tk.Text(content, width=80, height=18, font=("Consolas", 11))
    text.pack(anchor="w", pady=10)

    def open_file():
        path = filedialog.askopenfilename(
            initialdir=os.path.join(project_path, "logs"),
            filetypes=[("Log files", "*.txt *.log")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as file:
                data = file.read()
        except (OSError, UnicodeDecodeError) as error:
            messagebox.showerror("Error", str(error))
            return
        text.delete("1.0", tk.END)
        text.insert("1.0", data)

    def save_logs():
        saved = 0
        wrong = []
        for line in text.get("1.0", tk.END).splitlines():
            if line.strip() == "":
                continue
            parts = line.split(",")
            if len(parts) == 2:
                event_type = parts[1].strip().title()
                event = SecurityEvent(None, parts[0].strip(), event_type,
                                      RULES.get(event_type, "Low"))
                if event.is_valid_ip() and event_type != "":
                    event.save_to_database()
                    saved += 1
                    continue
            wrong.append(line)

        # فقط خط‌های اشتباه باقی می‌مانند تا اصلاح شوند
        text.delete("1.0", tk.END)
        text.insert("1.0", "\n".join(wrong))
        messagebox.showinfo("Result",
                            f"Saved: {saved}\nWrong lines: {len(wrong)}")

    buttons = tk.Frame(content, bg=BACKGROUND)
    buttons.pack(anchor="w")
    create_button(buttons, "Open log file", open_file).pack(side="left")
    create_button(buttons, "Analyze and save",
                  save_logs).pack(side="left", padx=8)


def show_alerts():
    open_page("Security Alerts")
    alerts = load_analyzer().analyze_events()
    create_table(("Event ID", "IP Address", "Alert"), alerts, 13)
    tk.Label(content, text=f"Total Alerts: {len(alerts)}", font=FONT,
             bg=BACKGROUND).pack(anchor="w", pady=8)
    create_button(content, "Save Report", save_report).pack(anchor="w")


def save_report():
    try:
        path = load_analyzer().save_report()
        messagebox.showinfo("Success", f"Report saved:\n{path}")
    except OSError as error:
        messagebox.showerror("Error", str(error))


def backup_database():
    # کپی فایل غیر متنی (دیتابیس) با حالت rb و wb
    folder = os.path.join(project_path, "backups")
    try:
        os.makedirs(folder, exist_ok=True)
        with open(database_path, "rb") as source:
            data = source.read()
        with open(os.path.join(folder, "siem_backup.db"), "wb") as target:
            target.write(data)
        messagebox.showinfo("Success", "Backup created!")
    except OSError as error:
        messagebox.showerror("Error", str(error))


def show_database_error(error_type, error, trace):
    messagebox.showerror("Error", str(error))


root = tk.Tk()
root.title("SIEM Manager")
root.geometry("960x620")
root.resizable(False, False)
root.config(bg=BACKGROUND)
root.report_callback_exception = show_database_error

style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", font=FONT, rowheight=27)
style.map("Treeview", background=[("selected", ACCENT)])

sidebar = tk.Frame(root, bg=SIDEBAR, width=200)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)
content = tk.Frame(root, bg=BACKGROUND, padx=25, pady=20)
content.pack(side="left", fill="both", expand=True)

tk.Label(sidebar, text="SIEM Manager", font=("Segoe UI Light", 17),
         bg=SIDEBAR, fg="white").pack(anchor="w", padx=18, pady=(25, 30))

pages = [("Dashboard", show_dashboard), ("Events", show_events),
         ("New Event", show_new_event), ("Collect Logs", show_logs),
         ("Alerts", show_alerts)]
for name, command in pages:
    tk.Button(sidebar, text=name, command=command, font=FONT, bg=SIDEBAR,
              fg="white", relief="flat", bd=0, highlightthickness=0,
              anchor="w", padx=20, pady=8).pack(fill="x")

menu_bar = tk.Menu(root)
file_menu = tk.Menu(menu_bar, tearoff=0)
file_menu.add_command(label="Save report", command=save_report)
file_menu.add_command(label="Backup database", command=backup_database)
file_menu.add_separator()
file_menu.add_command(label="Exit", command=root.destroy)
menu_bar.add_cascade(label="File", menu=file_menu)
root.config(menu=menu_bar)

show_dashboard()
root.mainloop()

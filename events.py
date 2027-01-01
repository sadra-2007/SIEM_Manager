import sqlite3
from database.db import database_path

# قواعد تشخیص: نوع رخداد و سطح خطر آن
RULES = {
    "Successful Login": "Low",
    "Failed Login": "Medium",
    "Multiple Failed Logins": "High",
    "Port Scan": "High",
    "Malware Detected": "High"
}


def run_query(sql, values=()):
    connection = sqlite3.connect(database_path)
    cursor = connection.cursor()
    cursor.execute(sql, values)
    rows = cursor.fetchall()
    connection.commit()
    connection.close()
    return rows


class SecurityEvent:

    def __init__(self, event_id, ip_address, event_type, severity):
        self.event_id = event_id
        self.ip_address = ip_address
        self.event_type = event_type
        self.severity = severity

    def is_valid_ip(self):
        parts = self.ip_address.split(".")
        if len(parts) != 4:
            return False
        for part in parts:
            if not part.isdecimal() or int(part) > 255:
                return False
        return True

    def save_to_database(self):
        # اگر event_id برابر None باشد، دیتابیس خودش شماره می‌دهد
        run_query("INSERT INTO security_events VALUES (?, ?, ?, ?)",
                  (self.event_id, self.ip_address,
                   self.event_type, self.severity))

    def update_in_database(self):
        run_query("UPDATE security_events SET ip_address = ?, event_type = ?, "
                  "severity = ? WHERE id = ?",
                  (self.ip_address, self.event_type,
                   self.severity, self.event_id))

    def delete_from_database(self):
        run_query("DELETE FROM security_events WHERE id = ?",
                  (self.event_id,))


def select_events(word=""):
    like = "%" + word + "%"
    return run_query("SELECT * FROM security_events WHERE ip_address LIKE ? "
                     "OR event_type LIKE ? ORDER BY id", (like, like))

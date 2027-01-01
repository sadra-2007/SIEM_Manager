import os
from events import SecurityEvent, select_events

project_path = os.path.dirname(os.path.abspath(__file__))


class SecurityAnalyzer:

    def __init__(self):
        self.events = []

    def load_events(self):
        self.events = []
        for row in select_events():
            self.events.append(SecurityEvent(row[0], row[1], row[2], row[3]))

    def analyze_events(self):
        alerts = []
        failed = {}  # تعداد ورود ناموفق هر IP

        for event in self.events:
            if event.event_type == "Multiple Failed Logins":
                alerts.append((event.event_id, event.ip_address,
                               "Suspicious Login"))
            elif event.severity == "High":
                alerts.append((event.event_id, event.ip_address, "High Risk"))
            elif event.severity == "Medium":
                alerts.append((event.event_id, event.ip_address,
                               "Needs Review"))

            if event.event_type == "Failed Login":
                ip = event.ip_address
                failed[ip] = failed.get(ip, 0) + 1
                if failed[ip] == 3:
                    alerts.append((event.event_id, ip, "Brute Force Attack"))

        return alerts

    def count_severity(self):
        counts = {"Low": 0, "Medium": 0, "High": 0}
        for event in self.events:
            if event.severity in counts:
                counts[event.severity] += 1
        return counts

    def save_report(self):
        folder = os.path.join(project_path, "reports")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "security_report.txt")
        alerts = self.analyze_events()

        with open(path, "w", encoding="utf-8") as file:
            file.write("SIEM SECURITY REPORT\n" + "=" * 40 + "\n\n")
            for alert in alerts:
                file.write(f"Event ID: {alert[0]}\nIP Address: {alert[1]}\n"
                           f"Alert: {alert[2]}\n" + "-" * 40 + "\n")
            file.write(f"\nTotal Alerts: {len(alerts)}\n")

        return path

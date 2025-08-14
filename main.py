# In file: main.py
import sys
from PyQt5.QtWidgets import QApplication, qApp
from PyQt5.QtCore import QSettings
from database import initialize_db
from main_dashboard import MainDashboard

def load_theme():
    settings = QSettings("PriorCoder", "InstituteManager")
    theme = settings.value("theme", "dark_theme.qss")
    try:
        with open(f"themes/{theme}", "r") as f:
            qApp.setStyleSheet(f.read())
    except FileNotFoundError:
        print(f"Warning: Theme file '{theme}' not found.")

if __name__ == "__main__":
    initialize_db()
    app = QApplication(sys.argv)
    window = MainDashboard()
    load_theme() # Load theme *after* main window is created
    window.show()
    sys.exit(app.exec_())
# In file: downloads_page.py (Corrected)

import os
import sys
import subprocess
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QListWidget, QListWidgetItem, QPushButton, QHBoxLayout, QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon

class DownloadsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.receipts_dir = "receipts"
        os.makedirs(self.receipts_dir, exist_ok=True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title_layout = QHBoxLayout()
        title_layout.addWidget(QLabel("<b>Downloaded Receipts</b>"))
        title_layout.addStretch()
        refresh_button = QPushButton("Refresh List")
        refresh_button.clicked.connect(self.populate_files)
        title_layout.addWidget(refresh_button)
        layout.addLayout(title_layout)

        self.file_list_widget = QListWidget()
        self.file_list_widget.itemDoubleClicked.connect(self.open_file)
        layout.addWidget(self.file_list_widget)

        open_button = QPushButton("Open Selected PDF")
        open_button.clicked.connect(self.open_selected_file)
        layout.addWidget(open_button)

        self.populate_files()

    def populate_files(self):
        self.file_list_widget.clear()
        try:
            files = [f for f in os.listdir(self.receipts_dir) if f.endswith('.pdf')]
            if not files:
                self.file_list_widget.addItem("No receipts found.")
            else:
                for filename in sorted(files, reverse=True):
                    # --- THIS IS THE CORRECTED LINE ---
                    item = QListWidgetItem(QIcon("resources/download.svg"), filename)
                    self.file_list_widget.addItem(item)
        except Exception as e:
            self.file_list_widget.addItem(f"Error reading directory: {e}")

    def open_selected_file(self):
        currentItem = self.file_list_widget.currentItem()
        if currentItem:
            self.open_file(currentItem)

    def open_file(self, item):
        filename = item.text()
        filepath = os.path.join(self.receipts_dir, filename)
        
        try:
            if sys.platform == "win32":
                os.startfile(os.path.abspath(filepath))
            elif sys.platform == "darwin": # macOS
                subprocess.run(["open", filepath], check=True)
            else: # linux
                subprocess.run(["xdg-open", filepath], check=True)
        except (FileNotFoundError, subprocess.CalledProcessError, AttributeError) as e:
            print(f"Could not open file: {e}")
            if 'startfile' in str(e) and sys.platform == "win32":
                try:
                    subprocess.run(["explorer", os.path.abspath(filepath)], check=True)
                except Exception as ex:
                    print(f"Explorer fallback also failed: {ex}")
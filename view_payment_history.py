# In file: view_payment_history.py

import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QTableWidget, QTableWidgetItem,
    QPushButton, QMessageBox, QHeaderView
)
from PyQt5.QtPrintSupport import QPrinter
from PyQt5.QtGui import QPainter, QFont, QPen, QColor, QFontMetrics
from database import get_payment_history
from PyQt5.QtCore import Qt

class ViewPaymentHistory(QWidget):
    def __init__(self):
        super().__init__()
        # The UI layout remains the same
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("<b>Search by Student ID or Name:</b>"))
        self.student_input = QLineEdit(placeholderText="Required")
        search_layout.addWidget(self.student_input)
        search_layout.addWidget(QLabel("<b>Filter by Course Name:</b>"))
        self.course_input = QLineEdit(placeholderText="Optional")
        search_layout.addWidget(self.course_input)
        self.search_btn = QPushButton("Search")
        self.search_btn.clicked.connect(self.search_payments)
        search_layout.addWidget(self.search_btn)
        layout.addLayout(search_layout)

        self.results_table = QTableWidget(columnCount=6)
        self.results_table.setHorizontalHeaderLabels(["Receipt No", "Student Name", "Student ID", "Course", "Amount Paid", "Date"])
        self.results_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.results_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.results_table.setSelectionMode(QTableWidget.SingleSelection)
        self.results_table.setSortingEnabled(True)
        self.results_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.results_table)

        self.print_btn = QPushButton("Generate PDF Receipt for Selected Payment")
        self.print_btn.clicked.connect(self.generate_payment_memo)
        layout.addWidget(self.print_btn)

        self.setLayout(layout)

    def search_payments(self):
        student_key = self.student_input.text().strip()
        if not student_key:
            QMessageBox.warning(self, "Input Error", "Student ID or Name is required to search.")
            return

        self.results_table.setRowCount(0)
        payments = get_payment_history(student_key, self.course_input.text().strip())

        for _, receipt_no, student_id, name, course, amount, date in payments:
            row = self.results_table.rowCount()
            self.results_table.insertRow(row)
            self.results_table.setItem(row, 0, QTableWidgetItem(receipt_no))
            self.results_table.setItem(row, 1, QTableWidgetItem(name))
            self.results_table.setItem(row, 2, QTableWidgetItem(student_id))
            self.results_table.setItem(row, 3, QTableWidgetItem(course))
            self.results_table.setItem(row, 4, QTableWidgetItem(f"₹{amount}"))
            self.results_table.setItem(row, 5, QTableWidgetItem(date))

    def generate_payment_memo(self):
        row = self.results_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "No Selection", "Please select a payment record to generate a PDF receipt.")
            return

        data = {
            "receipt_no": self.results_table.item(row, 0).text(),
            "name": self.results_table.item(row, 1).text(),
            "student_id": self.results_table.item(row, 2).text(),
            "course": self.results_table.item(row, 3).text(),
            "amount": int(self.results_table.item(row, 4).text().replace('₹', '')),
            "date": self.results_table.item(row, 5).text()
        }
        
        receipts_dir = "receipts"
        os.makedirs(receipts_dir, exist_ok=True)
        filename = os.path.join(receipts_dir, f"receipt_{data['receipt_no']}.pdf")

        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(filename)
        printer.setPageSize(QPrinter.A4)
        printer.setPageMargins(0, 0, 0, 0, QPrinter.Millimeter)

        painter = QPainter()
        if not painter.begin(printer):
            QMessageBox.critical(self, "Error", "Failed to create PDF. Check file permissions.")
            return

        try:
            page_rect = painter.viewport()
            page_width = page_rect.width()
            page_height = page_rect.height()

            left_margin = page_width * 0.08
            right_margin = page_width * 0.92
            
            header_font = QFont("Helvetica", 18, QFont.Bold)
            address_font = QFont("Helvetica", 10)
            title_font = QFont("Helvetica", 16, QFont.Bold)
            label_font = QFont("Helvetica", 10)
            data_font = QFont("Helvetica", 10, QFont.Bold)
            
            header_color = QColor("#0D47A1")
            main_text_color = QColor("#212121")
            label_color = QColor("#757575")
            line_color = QColor("#E0E0E0")

            def draw_right_aligned_text(y, text):
                fm = QFontMetrics(painter.font())
                painter.drawText(int(right_margin - fm.horizontalAdvance(text)), int(y), text)

            # --- 1. Header Section ---
            y_pos = page_height * 0.05
            painter.setPen(header_color)
            painter.setFont(header_font)
            painter.drawText(int(left_margin), int(y_pos), "PriorCoder Tech Studio")

            y_pos = page_height * 0.08
            painter.setPen(main_text_color)
            painter.setFont(address_font)
            painter.drawText(int(left_margin), int(y_pos), "Gobind Nagar, St. No. 8, Chd Road, Ludhiana, Punjab - 141015")

            y_pos = page_height * 0.12
            painter.setPen(QPen(line_color, 4))
            painter.drawLine(int(left_margin), int(y_pos), int(right_margin), int(y_pos))

            # --- 2. Title and Receipt Info ---
            y_pos = page_height * 0.17 # Vertical position for the main "FEE RECEIPT" title
            painter.setPen(main_text_color)
            painter.setFont(title_font)
            painter.drawText(int(left_margin), int(y_pos), "FEE RECEIPT")
            
            # --- THIS IS THE CORRECTED SECTION ---
            # Use two separate, distinct vertical positions
            y_receipt_no = page_height * 0.16
            y_date = page_height * 0.18
            painter.setFont(label_font)
            draw_right_aligned_text(y_receipt_no, f"Receipt No: {data['receipt_no']}")
            draw_right_aligned_text(y_date, f"Date: {data['date']}")
            
            # --- 3. Billed To Section ---
            y_pos = page_height * 0.24
            painter.setPen(label_color)
            painter.setFont(label_font)
            painter.drawText(int(left_margin), int(y_pos), "RECEIVED FROM")

            y_pos = page_height * 0.27
            painter.setPen(main_text_color)
            painter.setFont(data_font)
            painter.drawText(int(left_margin), int(y_pos), data['name'])

            y_pos = page_height * 0.30
            painter.setFont(label_font)
            painter.drawText(int(left_margin), int(y_pos), f"Student ID: {data['student_id']}")

            # --- 4. Details Table ---
            y_pos = page_height * 0.38
            painter.setFont(data_font)
            painter.drawText(int(left_margin), int(y_pos), "DESCRIPTION")
            draw_right_aligned_text(y_pos, "AMOUNT")

            y_pos = page_height * 0.41
            painter.setPen(QPen(line_color, 2))
            painter.drawLine(int(left_margin), int(y_pos), int(right_margin), int(y_pos))

            y_pos = page_height * 0.44
            painter.setPen(main_text_color)
            painter.setFont(label_font)
            painter.drawText(int(left_margin), int(y_pos), f"Payment for {data['course']} course.")
            draw_right_aligned_text(y_pos, f"₹ {data['amount']:.2f}")

            y_pos = page_height * 0.48
            painter.setPen(QPen(line_color, 2))
            painter.drawLine(int(left_margin), int(y_pos), int(right_margin), int(y_pos))

            # --- 5. Grand Total ---
            y_pos = page_height * 0.51
            painter.setFont(title_font)
            painter.drawText(int(left_margin), int(y_pos), "Total Paid")
            draw_right_aligned_text(y_pos, f"₹ {data['amount']:.2f}")

            # --- 6. Signature ---
            y_pos = page_height * 0.65
            painter.setPen(label_color)
            painter.setFont(label_font)
            signature_x = right_margin - 400
            painter.drawLine(int(signature_x), int(y_pos), int(right_margin), int(y_pos))
            
            y_pos = page_height * 0.68
            painter.drawText(int(signature_x), int(y_pos), "Received by (Signature)")
            
            # --- 7. Footer ---
            y_pos = page_height * 0.95
            painter.drawText(int(left_margin), int(y_pos), "This is a computer-generated receipt. Thank you for your payment!")

        finally:
            painter.end()

        QMessageBox.information(self, "PDF Saved", f"Professional receipt saved to:\n{os.path.abspath(filename)}")
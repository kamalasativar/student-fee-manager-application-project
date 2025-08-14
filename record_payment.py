from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton,
    QListWidget, QMessageBox, QInputDialog, QListWidgetItem
)
from PyQt5.QtGui import QColor
from PyQt5.QtCore import Qt
from database import get_enrollments_by_student_identifier, add_payment
from datetime import datetime

class RecordPayment(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        layout.addWidget(QLabel("<b>Search Student by ID or Name:</b>"))
        self.search_input = QLineEdit(placeholderText="Start typing a name or student ID...")
        self.search_input.textChanged.connect(self.search_enrollments)
        layout.addWidget(self.search_input)

        layout.addWidget(QLabel("<b>Select Enrolled Course to Pay For:</b>"))
        self.enrollment_list = QListWidget()
        self.enrollment_list.setStyleSheet("QListWidget::item { padding: 8px; }")
        layout.addWidget(self.enrollment_list)

        self.pay_button = QPushButton("Record Payment for Selected Course")
        self.pay_button.clicked.connect(self.record_payment)
        layout.addWidget(self.pay_button)

        self.setLayout(layout)
        self.enrollments = []

    def search_enrollments(self):
        keyword = self.search_input.text().strip()
        self.enrollment_list.clear()
        if not keyword:
            return

        self.enrollments = get_enrollments_by_student_identifier(keyword)
        if not self.enrollments:
            self.enrollment_list.addItem("No enrollments found for this student.")
            return

        for enroll_id, student_name, course_name, course_fee, paid in self.enrollments:
            pending = course_fee - paid
            
            display_text = (f"Student: {student_name} | Course: {course_name}\n"
                            f"Total: ₹{course_fee} | Paid: ₹{paid} | Pending: ₹{pending}")
            
            item = QListWidgetItem(display_text)
            item.setData(Qt.UserRole, enroll_id)
            
            if pending <= 0:
                item.setForeground(QColor("#A3BE8C"))
                item.setFlags(item.flags() & ~Qt.ItemIsEnabled)
            
            self.enrollment_list.addItem(item)

    def record_payment(self):
        item = self.enrollment_list.currentItem()
        if not item:
            QMessageBox.warning(self, "Selection Error", "Please select a course enrollment.")
            return

        enrollment_id = item.data(Qt.UserRole)
        if not enrollment_id: return

        total_fee = next((e[3] for e in self.enrollments if e[0] == enrollment_id), 0)
        total_paid = next((e[4] for e in self.enrollments if e[0] == enrollment_id), 0)
        
        pending = total_fee - total_paid
        if pending <= 0:
             QMessageBox.information(self, "Fully Paid", "This course is already fully paid.")
             return

        amount, ok = QInputDialog.getInt(self, "Enter Payment", f"Enter amount to pay (Max: ₹{pending}):", 
                                          min=1, max=pending)
        if ok:
            receipt_no = add_payment(enrollment_id, amount, datetime.now().strftime("%Y-%m-%d"))
            QMessageBox.information(self, "Success", f"Payment of ₹{amount} recorded.\nReceipt No: {receipt_no}")
            self.search_enrollments()
# In file: student_manager.py
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QMessageBox, QSizePolicy, QHeaderView
)
from database import add_student, get_students, delete_student, update_student
from utils import create_delete_button, EditStudentDialog

class StudentManager(QWidget):
    def __init__(self):
        super().__init__()
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        form_layout = QVBoxLayout()
        form_layout.addWidget(QLabel("<b>Add New Student:</b>"))
        self.name_input = QLineEdit(placeholderText="Name (required)")
        form_layout.addWidget(self.name_input)
        self.phone_input = QLineEdit(placeholderText="Phone Number (required)")
        form_layout.addWidget(self.phone_input)
        self.email_input = QLineEdit(placeholderText="Email (optional)")
        form_layout.addWidget(self.email_input)
        self.address_input = QLineEdit(placeholderText="Address (optional)")
        form_layout.addWidget(self.address_input)
        self.add_button = QPushButton("Add Student")
        self.add_button.clicked.connect(self.handle_add_student)
        form_layout.addWidget(self.add_button)
        main_layout.addLayout(form_layout)

        controls_layout = QHBoxLayout()
        self.search_input = QLineEdit(placeholderText="Search by student name or ID...")
        self.search_input.textChanged.connect(self.filter_students)
        controls_layout.addWidget(self.search_input)
        self.edit_button = QPushButton("Edit Selected Student")
        self.edit_button.clicked.connect(self.handle_edit_student)
        self.edit_button.setEnabled(False)
        controls_layout.addWidget(self.edit_button)
        main_layout.addLayout(controls_layout)

        self.student_table = QTableWidget()
        self.student_table.setColumnCount(6)
        self.student_table.setHorizontalHeaderLabels(["ID", "Student ID", "Name", "Phone", "Email", "Actions"])
        self.student_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.student_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.student_table.setSelectionMode(QTableWidget.SingleSelection)
        self.student_table.setSortingEnabled(True)
        self.student_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.student_table.itemSelectionChanged.connect(lambda: self.edit_button.setEnabled(True))

        header = self.student_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        main_layout.addWidget(self.student_table)

        self.setLayout(main_layout)
        self.refresh_data()

    def handle_add_student(self):
        name = self.name_input.text().strip()
        phone = self.phone_input.text().strip()
        if not name or not phone:
            QMessageBox.warning(self, "Input Error", "Name and phone number are required.")
            return

        add_student(name, phone, self.email_input.text().strip(), self.address_input.text().strip())
        self.name_input.clear()
        self.phone_input.clear()
        self.email_input.clear()
        self.address_input.clear()
        self.search_input.clear()
        QMessageBox.information(self, "Success", f"Student '{name}' added successfully.")
        self.refresh_data()
    
    def handle_edit_student(self):
        row = self.student_table.currentRow()
        if row < 0: return

        db_id = int(self.student_table.item(row, 0).text())
        current_data = next((s for s in self.all_students if s[0] == db_id), None)
        if not current_data: return

        dialog = EditStudentDialog({
            "name": current_data[2], "phone": current_data[3],
            "email": current_data[4] or '', "address": current_data[5] or ''
        }, self)
        
        if dialog.exec_():
            new_data = dialog.get_data()
            if new_data is None:
                QMessageBox.warning(self, "Input Error", "Name and Phone are required fields.")
                return
            update_student(db_id, new_data["name"], new_data["phone"], new_data["email"], new_data["address"])
            QMessageBox.information(self, "Success", "Student details updated.")
            self.refresh_data()
        
        self.student_table.clearSelection()

    def refresh_data(self):
        self.edit_button.setEnabled(False)
        self.all_students = get_students()
        self.filter_students()

    def filter_students(self):
        filter_text = self.search_input.text().strip().lower()
        self.student_table.setRowCount(0)
        
        for db_id, student_id_str, name, phone, email, _ in self.all_students:
            if filter_text and not (filter_text in name.lower() or filter_text in student_id_str.lower()):
                continue
            
            row = self.student_table.rowCount()
            self.student_table.insertRow(row)

            self.student_table.setItem(row, 0, QTableWidgetItem(str(db_id)))
            self.student_table.setItem(row, 1, QTableWidgetItem(student_id_str))
            self.student_table.setItem(row, 2, QTableWidgetItem(name))
            self.student_table.setItem(row, 3, QTableWidgetItem(phone))
            self.student_table.setItem(row, 4, QTableWidgetItem(email or ''))
            
            # --- THIS IS THE FIX ---
            # The lambda now accepts the 'checked' argument from the signal,
            # preventing it from overwriting the student ID ('sid').
            delete_button = create_delete_button(lambda checked, sid=db_id: self.confirm_delete_student(sid))
            self.student_table.setCellWidget(row, 5, delete_button)
        
        self.student_table.hideColumn(0)

    def confirm_delete_student(self, student_id):
        reply = QMessageBox.question(self, 'Confirm Delete',
                                     'Are you sure you want to delete this student?\n'
                                     'All their enrollments and payments will be permanently removed.',
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            delete_student(student_id)
            self.refresh_data()
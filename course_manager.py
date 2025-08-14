# In file: course_manager.py
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QSizePolicy, QHeaderView
)
from PyQt5.QtCore import Qt
from database import get_courses, add_course, delete_course, course_exists, update_course
from utils import create_delete_button, EditCourseDialog

class CourseManager(QWidget):
    def __init__(self):
        super().__init__()
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        form_layout = QVBoxLayout()
        form_layout.addWidget(QLabel("<b>Add New Course:</b>"))
        self.course_input = QLineEdit(placeholderText="Enter course name")
        form_layout.addWidget(self.course_input)
        self.fee_input = QLineEdit(placeholderText="Enter course fee")
        form_layout.addWidget(self.fee_input)
        self.duration_input = QLineEdit(placeholderText="Enter duration (in months)")
        form_layout.addWidget(self.duration_input)
        self.add_button = QPushButton("Add Course")
        self.add_button.clicked.connect(self.handle_add_course)
        form_layout.addWidget(self.add_button)
        main_layout.addLayout(form_layout)

        controls_layout = QHBoxLayout()
        self.search_input = QLineEdit(placeholderText="Search by course name...")
        self.search_input.textChanged.connect(self.filter_courses)
        controls_layout.addWidget(self.search_input)
        self.edit_button = QPushButton("Edit Selected Course")
        self.edit_button.clicked.connect(self.handle_edit_course)
        self.edit_button.setEnabled(False)
        controls_layout.addWidget(self.edit_button)
        main_layout.addLayout(controls_layout)

        self.course_table = QTableWidget()
        self.course_table.setColumnCount(5)
        self.course_table.setHorizontalHeaderLabels(["ID", "Name", "Fee", "Duration (months)", "Actions"])
        self.course_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.course_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.course_table.setSelectionMode(QTableWidget.SingleSelection)
        self.course_table.setSortingEnabled(True)
        self.course_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.course_table.itemSelectionChanged.connect(lambda: self.edit_button.setEnabled(True))
        
        header = self.course_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        main_layout.addWidget(self.course_table)

        self.setLayout(main_layout)
        self.refresh_data()

    def handle_add_course(self):
        name = self.course_input.text().strip()
        fee_text = self.fee_input.text().strip()
        duration_text = self.duration_input.text().strip()

        if not all([name, fee_text, duration_text]):
            QMessageBox.warning(self, "Input Error", "All fields are required.")
            return

        if not any(c.isalpha() for c in name) or not name.replace(' ', '').isalnum():
            QMessageBox.warning(self, "Input Error", "Course name must be alphanumeric and contain letters.")
            return
        if course_exists(name):
            QMessageBox.warning(self, "Input Error", "A course with this name already exists.")
            return
        try:
            fee = int(fee_text)
            if not (0 < fee <= 1000000): raise ValueError()
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Fee must be a number between 1 and 1,000,000.")
            return
        try:
            duration = int(duration_text)
            if not (0 < duration <= 60): raise ValueError()
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Duration must be an integer between 1 and 60 months.")
            return

        add_course(name, fee, duration)
        self.course_input.clear()
        self.fee_input.clear()
        self.duration_input.clear()
        self.search_input.clear()
        QMessageBox.information(self, "Success", f"Course '{name}' added successfully.")
        self.refresh_data()

    def handle_edit_course(self):
        row = self.course_table.currentRow()
        if row < 0: return

        course_id = int(self.course_table.item(row, 0).text())
        dialog = EditCourseDialog(self.course_table.item(row, 1).text(),
                                  self.course_table.item(row, 2).text().replace('₹', ''),
                                  self.course_table.item(row, 3).text(), self)
        if dialog.exec_():
            result = dialog.get_data()
            if result is None:
                QMessageBox.warning(self, "Input Error", "Invalid data entered. Please check all fields.")
                return
            
            name, fee, duration = result
            if course_exists(name, exclude_id=course_id):
                QMessageBox.warning(self, "Input Error", "Another course with this name already exists.")
                return
            update_course(course_id, name, fee, duration)
            QMessageBox.information(self, "Success", "Course updated successfully.")
            # --- THIS TYPO IS NOW FIXED ---
            self.refresh_data()
        
        self.course_table.clearSelection()

    def refresh_data(self):
        self.edit_button.setEnabled(False)
        self.all_courses = get_courses()
        self.filter_courses()

    def filter_courses(self):
        filter_text = self.search_input.text().strip().lower()
        self.course_table.setRowCount(0)
        for course_id, name, fee, duration in self.all_courses:
            if filter_text and filter_text not in name.lower():
                continue
            
            row = self.course_table.rowCount()
            self.course_table.insertRow(row)

            self.course_table.setItem(row, 0, QTableWidgetItem(str(course_id)))
            self.course_table.setItem(row, 1, QTableWidgetItem(name))
            self.course_table.setItem(row, 2, QTableWidgetItem(f"₹{fee}"))
            self.course_table.setItem(row, 3, QTableWidgetItem(str(duration)))
            # The lambda here was already correct in my debug code, so it remains.
            delete_button = create_delete_button(lambda checked, cid=course_id: self.confirm_delete_course(cid))
            self.course_table.setCellWidget(row, 4, delete_button)
        self.course_table.hideColumn(0)

    def confirm_delete_course(self, course_id):
        reply = QMessageBox.question(self, 'Confirm Delete', 
                                     'Are you sure you want to delete this course?\n'
                                     'All related enrollments and payments will also be deleted.',
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            delete_course(course_id)
            self.refresh_data()
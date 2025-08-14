# In file: enroll_student.py
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QSizePolicy, QHeaderView, QSplitter
)
from PyQt5.QtGui import QColor
from database import get_all_students, get_all_courses, enroll_student, get_student_enrollments, can_unenroll, unenroll_student
from datetime import datetime
from PyQt5.QtCore import Qt

class EnrollStudent(QWidget):
    def __init__(self):
        super().__init__()
        main_layout = QHBoxLayout(self)
        splitter = QSplitter(Qt.Horizontal)

        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(10, 10, 10, 10)
        left_layout.addWidget(QLabel("<b>1. Select a Student:</b>"))
        self.student_search = QLineEdit(placeholderText="Search by student name or ID...")
        self.student_search.textChanged.connect(self.filter_students)
        left_layout.addWidget(self.student_search)

        self.student_table = QTableWidget(columnCount=2)
        self.student_table.setHorizontalHeaderLabels(["Student ID", "Name"])
        self.student_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.student_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.student_table.setSelectionMode(QTableWidget.SingleSelection)
        self.student_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.student_table.itemSelectionChanged.connect(self.student_selected)
        left_layout.addWidget(self.student_table)

        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(10, 10, 10, 10)
        right_layout.addWidget(QLabel("<b>2. Select a Course to Enroll/Unenroll:</b>"))
        self.course_search = QLineEdit(placeholderText="Search by course name...")
        self.course_search.textChanged.connect(self.filter_courses)
        right_layout.addWidget(self.course_search)

        self.course_table = QTableWidget(columnCount=4)
        self.course_table.setHorizontalHeaderLabels(["Status", "Course Name", "Fee", "Duration"])
        self.course_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.course_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.course_table.setSelectionMode(QTableWidget.SingleSelection)
        header = self.course_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.course_table.itemSelectionChanged.connect(self.update_button_states)
        right_layout.addWidget(self.course_table)

        button_layout = QHBoxLayout()
        self.enroll_button = QPushButton("Enroll")
        self.enroll_button.clicked.connect(self.enroll_selected)
        button_layout.addWidget(self.enroll_button)
        self.unenroll_button = QPushButton("Unenroll")
        self.unenroll_button.clicked.connect(self.unenroll_selected)
        button_layout.addWidget(self.unenroll_button)
        right_layout.addLayout(button_layout)

        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([400, 600])
        main_layout.addWidget(splitter)
        
        self.selected_student_db_id = None
        self.enrolled_courses = {}

        self.refresh_data()
        
    def refresh_data(self):
        self.all_students = get_all_students()
        self.all_courses = get_all_courses()
        
        self.student_table.clearSelection()
        self.course_table.clearSelection()
        self.selected_student_db_id = None
        self.enrolled_courses = {}
        
        self.refresh_student_table()
        self.refresh_course_table()
        
        self.update_course_list_for_student()
        self.update_button_states()

    def update_button_states(self):
        student_selected = self.student_table.currentRow() >= 0
        course_row = self.course_table.currentRow()
        
        can_enroll = False
        can_unenroll_flag = False

        if student_selected and course_row >= 0:
            course_id = self.course_table.item(course_row, 1).data(Qt.UserRole)
            if course_id in self.enrolled_courses:
                enrollment_id = self.enrolled_courses.get(course_id)
                if can_unenroll(enrollment_id):
                    can_unenroll_flag = True
            else:
                can_enroll = True

        self.enroll_button.setEnabled(can_enroll)
        self.unenroll_button.setEnabled(can_unenroll_flag)

    def refresh_student_table(self):
        self.student_table.blockSignals(True)
        self.student_table.setRowCount(0)
        for db_id, student_id_str, name in self.all_students:
            row = self.student_table.rowCount()
            self.student_table.insertRow(row)
            
            id_item = QTableWidgetItem(student_id_str)
            id_item.setData(Qt.UserRole, db_id)
            self.student_table.setItem(row, 0, id_item)
            self.student_table.setItem(row, 1, QTableWidgetItem(name))
        
        self.filter_students()
        self.student_table.blockSignals(False)

    def refresh_course_table(self):
        self.course_table.blockSignals(True)
        self.course_table.setRowCount(0)
        for db_id, name, fee, duration in self.all_courses:
            row = self.course_table.rowCount()
            self.course_table.insertRow(row)
            
            name_item = QTableWidgetItem(name)
            name_item.setData(Qt.UserRole, db_id)
            
            self.course_table.setItem(row, 0, QTableWidgetItem())
            self.course_table.setItem(row, 1, name_item)
            self.course_table.setItem(row, 2, QTableWidgetItem(f"₹{fee}"))
            self.course_table.setItem(row, 3, QTableWidgetItem(f"{duration} months"))
            
        self.filter_courses()
        self.course_table.blockSignals(False)

    def filter_students(self):
        filter_text = self.student_search.text().strip().lower()
        for row in range(self.student_table.rowCount()):
            name_item = self.student_table.item(row, 1)
            sid_item = self.student_table.item(row, 0)
            
            if not filter_text:
                self.student_table.setRowHidden(row, False)
                continue

            if name_item and sid_item:
                name = name_item.text().lower()
                sid = sid_item.text().lower()
                is_match = filter_text in name or filter_text in sid
                self.student_table.setRowHidden(row, not is_match)

    def filter_courses(self):
        filter_text = self.course_search.text().strip().lower()
        for row in range(self.course_table.rowCount()):
            name_item = self.course_table.item(row, 1)

            if not filter_text:
                self.course_table.setRowHidden(row, False)
                continue

            if name_item:
                name = name_item.text().lower()
                is_match = filter_text in name
                self.course_table.setRowHidden(row, not is_match)

    def student_selected(self):
        self.course_table.clearSelection()
        row = self.student_table.currentRow()
        if row < 0:
            self.selected_student_db_id = None
            self.enrolled_courses = {}
        else:
            self.selected_student_db_id = self.student_table.item(row, 0).data(Qt.UserRole)
            self.enrolled_courses = get_student_enrollments(self.selected_student_db_id)
        
        self.update_course_list_for_student()
        self.update_button_states()

    def update_course_list_for_student(self):
        for row in range(self.course_table.rowCount()):
            course_id = self.course_table.item(row, 1).data(Qt.UserRole)
            status_item = self.course_table.item(row, 0)
            
            if course_id in self.enrolled_courses:
                status_item.setText("✓ Enrolled")
                status_item.setForeground(QColor("#BF616A"))
            else:
                status_item.setText("Available")
                status_item.setForeground(QColor("#A3BE8C"))

    def enroll_selected(self):
        s_row, c_row = self.student_table.currentRow(), self.course_table.currentRow()
        if s_row < 0 or c_row < 0:
            QMessageBox.warning(self, "Selection Error", "Please select both a student and a course.")
            return

        student_db_id = self.student_table.item(s_row, 0).data(Qt.UserRole)
        student_name = self.student_table.item(s_row, 1).text()
        
        course_db_id = self.course_table.item(c_row, 1).data(Qt.UserRole)
        course_name = self.course_table.item(c_row, 1).text()
        fee = int(self.course_table.item(c_row, 2).text().replace("₹", ""))
        duration = self.course_table.item(c_row, 3).text().split()[0]
        
        enroll_student(student_db_id, student_name, course_db_id, course_name, fee, duration, datetime.now().strftime("%Y-%m-%d"))
        QMessageBox.information(self, "Success", f"{student_name} has been enrolled in {course_name}.")
        self.student_selected()

    def unenroll_selected(self):
        s_row, c_row = self.student_table.currentRow(), self.course_table.currentRow()
        if s_row < 0 or c_row < 0:
            QMessageBox.warning(self, "Selection Error", "Please select a student and an enrolled course.")
            return

        course_id = self.course_table.item(c_row, 1).data(Qt.UserRole)
        enrollment_id = self.enrolled_courses.get(course_id)
        
        if not enrollment_id:
            QMessageBox.warning(self, "Error", "This course is not enrolled for the selected student.")
            return

        success, message = unenroll_student(enrollment_id)
        if success:
             QMessageBox.information(self, "Success", message)
        else:
             QMessageBox.warning(self, "Unenroll Failed", message)

        self.student_selected()

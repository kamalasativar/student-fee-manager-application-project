# In file: utils.py
from PyQt5.QtWidgets import QPushButton, QDialog, QVBoxLayout, QLabel, QLineEdit, QDialogButtonBox
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import QSize

def create_delete_button(callback_function):
    """Creates a standard styled delete button using a direct file path."""
    print("### DEBUG ###: create_delete_button called in utils.py") ### DEBUG ###
    btn = QPushButton()
    btn.setIcon(QIcon("resources/trash-2.svg"))
    btn.setToolTip('Delete this item')
    btn.setFlat(True)
    btn.setFixedSize(32, 32)
    btn.setIconSize(QSize(20, 20))
    btn.setStyleSheet("background-color: transparent; border: none;")
    btn.clicked.connect(callback_function)
    print("### DEBUG ###: Button click signal connected.") ### DEBUG ###
    return btn

# ... The rest of the file (Edit dialogs) remains the same ...
class EditCourseDialog(QDialog):
    def __init__(self, name, fee, duration, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Course")
        layout = QVBoxLayout(self)
        self.name_edit = QLineEdit(name)
        self.fee_edit = QLineEdit(str(fee))
        self.duration_edit = QLineEdit(str(duration))
        layout.addWidget(QLabel("Course Name:"))
        layout.addWidget(self.name_edit)
        layout.addWidget(QLabel("Course Fee (₹):"))
        layout.addWidget(self.fee_edit)
        layout.addWidget(QLabel("Duration (months):"))
        layout.addWidget(self.duration_edit)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        try:
            name = self.name_edit.text().strip()
            fee = int(self.fee_edit.text().strip())
            duration = int(self.duration_edit.text().strip())
            if not name or fee <= 0 or duration <= 0:
                raise ValueError("Invalid data")
            return (name, fee, duration)
        except (ValueError, TypeError):
            return None

class EditStudentDialog(QDialog):
    def __init__(self, current_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Student Details")
        layout = QVBoxLayout(self)
        self.name_edit = QLineEdit(current_data["name"])
        self.phone_edit = QLineEdit(current_data["phone"])
        self.email_edit = QLineEdit(current_data["email"])
        self.address_edit = QLineEdit(current_data["address"])
        layout.addWidget(QLabel("Name:"))
        layout.addWidget(self.name_edit)
        layout.addWidget(QLabel("Phone:"))
        layout.addWidget(self.phone_edit)
        layout.addWidget(QLabel("Email:"))
        layout.addWidget(self.email_edit)
        layout.addWidget(QLabel("Address:"))
        layout.addWidget(self.address_edit)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        name = self.name_edit.text().strip()
        phone = self.phone_edit.text().strip()
        if not name or not phone:
            return None
        return {
            "name": name,
            "phone": phone,
            "email": self.email_edit.text().strip(),
            "address": self.address_edit.text().strip()
        }
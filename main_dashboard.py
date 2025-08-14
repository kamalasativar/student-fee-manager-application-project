# In file: main_dashboard.py
import os
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget,
    QLabel, qApp, QSpacerItem, QSizePolicy
)
from PyQt5.QtCore import Qt, QSize, QSettings, QPropertyAnimation, QEasingCurve, pyqtSignal
from PyQt5.QtGui import QIcon, QPixmap

from course_manager import CourseManager
from student_manager import StudentManager
from enroll_student import EnrollStudent
from record_payment import RecordPayment
from view_payment_history import ViewPaymentHistory
from downloads_page import DownloadsPage

class HTMLIconButton(QLabel):
    clicked = pyqtSignal()

    def __init__(self, icon_path="", text=""):
        super().__init__()
        self.setCursor(Qt.PointingHandCursor)
        self.setProperty("is_active", False)
        self.icon_path = icon_path
        self.text = text
        self.is_expanded = True
        self.update_content()

    def update_content(self):
        html_icon_path = self.icon_path.replace(os.sep, '/')
        
        if self.is_expanded:
            self.setText(f"""
                <table cellpadding="0" cellspacing="0" border="0">
                <tr>
                    <td><img src="{html_icon_path}" width="24" height="24"></td>
                    <td width="10"></td>
                    <td>{self.text}</td>
                </tr>
                </table>
            """)
        else:
            self.setText(f'<img src="{html_icon_path}" width="24" height="24">')
            self.setToolTip(self.text)

    def set_expanded(self, expanded):
        self.is_expanded = expanded
        self.update_content()
        if expanded:
            self.setToolTip("")

    def setActive(self, active):
        self.setProperty("is_active", active)
        self.style().polish(self)

    def mousePressEvent(self, event):
        self.clicked.emit()
        super().mousePressEvent(event)

class ClickableLabel(QLabel):
    clicked = pyqtSignal()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setCursor(Qt.PointingHandCursor)

    def mousePressEvent(self, event):
        self.clicked.emit()
        super().mousePressEvent(event)


class MainDashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("PriorCoder", "InstituteManager")
        self.setWindowTitle("PriorCoder Institute Management System")
        self.setGeometry(100, 100, 1400, 800)
        self.setMinimumSize(1200, 700)
        self.setWindowIcon(QIcon("resources/book-open.svg"))

        self.init_ui()
        self.load_theme()

    def init_ui(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.create_top_navbar()
        self.create_main_content_area()

        self.is_sidebar_expanded = self.settings.value("sidebarExpanded", True, type=bool)
        self.sidebar.setMinimumWidth(220 if self.is_sidebar_expanded else 70)
        self.update_sidebar_style()
        self.switch_page("home")

    def create_top_navbar(self):
        top_navbar = QWidget()
        top_navbar.setObjectName("top_navbar")
        top_navbar.setFixedHeight(50)
        top_navbar_layout = QHBoxLayout(top_navbar)
        top_navbar_layout.setContentsMargins(15, 0, 15, 0)

        self.sidebar_toggle_button = self.create_top_nav_button("resources/menu.svg", "Toggle Sidebar")
        self.sidebar_toggle_button.clicked.connect(self.toggle_sidebar)
        top_navbar_layout.addWidget(self.sidebar_toggle_button)
        
        app_title = QLabel("PriorCoder Manager")
        app_title.setObjectName("app_title")
        top_navbar_layout.addWidget(app_title)

        top_navbar_layout.addStretch()

        self.home_button = self.create_top_nav_button("resources/home.svg", "Home")
        self.home_button.clicked.connect(lambda: self.switch_page("home"))
        top_navbar_layout.addWidget(self.home_button)
        
        self.downloads_button = self.create_top_nav_button("resources/download.svg", "Downloads")
        self.downloads_button.clicked.connect(lambda: self.switch_page("downloads"))
        top_navbar_layout.addWidget(self.downloads_button)
        
        self.theme_button = self.create_top_nav_button("resources/sun.svg", "Toggle Theme")
        self.theme_button.clicked.connect(self.toggle_theme)
        top_navbar_layout.addWidget(self.theme_button)
        
        self.main_layout.addWidget(top_navbar)

    def create_main_content_area(self):
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        self.sidebar = QWidget()
        self.sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(10, 10, 10, 10)
        sidebar_layout.setAlignment(Qt.AlignTop)

        self.nav_buttons = {
            "home": HTMLIconButton("resources/home.svg", "Dashboard"),
            "courses": HTMLIconButton("resources/book-open.svg", "Courses"),
            "students": HTMLIconButton("resources/users.svg", "Students"),
            "enroll": HTMLIconButton("resources/user-plus.svg", "Enrollment"),
            "payment": HTMLIconButton("resources/credit-card.svg", "Payments"),
            "history": HTMLIconButton("resources/list.svg", "History"),
        }
        for name, button in self.nav_buttons.items():
            sidebar_layout.addWidget(button)
            button.clicked.connect(lambda n=name: self.switch_page(n))

        sidebar_layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))
        content_layout.addWidget(self.sidebar)

        self.content_area = QStackedWidget()
        self.content_area.setObjectName("content_area")
        self.setup_pages()
        content_layout.addWidget(self.content_area)

        self.main_layout.addLayout(content_layout)

    def create_top_nav_button(self, icon_path, tooltip):
        button = ClickableLabel()
        button.setPixmap(QPixmap(icon_path).scaled(22, 22, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        button.setToolTip(tooltip)
        button.setObjectName(tooltip.lower().replace(" ", "_") + "_button")
        return button

    def setup_pages(self):
        self.pages = {
            "home": self.create_home_page(),
            "courses": CourseManager(),
            "students": StudentManager(),
            "enroll": EnrollStudent(),
            "payment": RecordPayment(),
            "history": ViewPaymentHistory(),
            "downloads": DownloadsPage()
        }
        self.page_indices = {name: self.content_area.addWidget(widget) for name, widget in self.pages.items()}

    def create_home_page(self):
        home_page = QWidget()
        home_page.setObjectName("home_page")
        home_layout = QVBoxLayout(home_page)
        home_layout.setAlignment(Qt.AlignCenter)
        
        title = QLabel("Welcome to the Institute Manager")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)

        pixmap = QPixmap("resources/dashboard_bg.jpg")
        image_label = QLabel()
        if not pixmap.isNull():
            image_label.setPixmap(pixmap.scaled(800, 450, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            image_label.setText("Background image not found.")
        image_label.setAlignment(Qt.AlignCenter)

        home_layout.addWidget(title)
        home_layout.addWidget(image_label)
        return home_page

    def switch_page(self, name):
        for btn_name, btn in self.nav_buttons.items():
            btn.setActive(btn_name == name)
        
        # --- THIS IS THE MODIFIED PART ---
        widget_to_show = self.pages.get(name)
        
        if widget_to_show and hasattr(widget_to_show, 'refresh_data'):
            print(f"Refreshing data for {name} page...")
            widget_to_show.refresh_data()
        
        self.content_area.setCurrentIndex(self.page_indices[name])
        # --- END OF MODIFIED PART ---

    def toggle_sidebar(self):
        self.is_sidebar_expanded = not self.is_sidebar_expanded
        self.settings.setValue("sidebarExpanded", self.is_sidebar_expanded)
        
        start_width = self.sidebar.width()
        end_width = 220 if self.is_sidebar_expanded else 70
        
        self.animation = QPropertyAnimation(self.sidebar, b"minimumWidth")
        self.animation.setDuration(300)
        self.animation.setStartValue(start_width)
        self.animation.setEndValue(end_width)
        self.animation.setEasingCurve(QEasingCurve.InOutCubic)
        self.animation.start()
        
        self.update_sidebar_style()
        
    def update_sidebar_style(self):
        for button in self.nav_buttons.values():
            button.set_expanded(self.is_sidebar_expanded)

    def toggle_theme(self):
        current_theme_path = self.settings.value("theme", "dark_theme.qss")
        new_theme = "light_theme.qss" if current_theme_path == "dark_theme.qss" else "dark_theme.qss"
        self.settings.setValue("theme", new_theme)
        self.load_theme()

    def load_theme(self):
        theme_path = self.settings.value("theme", "dark_theme.qss")
        try:
            with open(f"themes/{theme_path}", "r") as f:
                qApp.setStyleSheet(f.read())
            
            new_icon_path = "resources/moon.svg" if theme_path == "light_theme.qss" else "resources/sun.svg"
            self.theme_button.setPixmap(QPixmap(new_icon_path).scaled(22, 22, Qt.KeepAspectRatio, Qt.SmoothTransformation))

        except FileNotFoundError:
            print(f"Warning: Theme file '{theme_path}' not found.")
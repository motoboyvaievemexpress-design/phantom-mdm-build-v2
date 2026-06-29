import sys
import bcrypt
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QLineEdit, QPushButton, QStackedWidget, QListWidget, 
                             QMessageBox, QFrame)
from PyQt6.QtCore import Qt

from database import Database
from adb_manager import ADBManager
from profile_manager import ProfileManager
from logs_manager import LogsManager
from tabs import DashboardTab, DNSTab, AppBlockerTab, LogsTab

# Estilo Dark/Neon
STYLESHEET = """
QMainWindow, QWidget {
    background-color: #121212;
    color: #E0E0E0;
    font-family: 'Segoe UI', sans-serif;
}
QFrame#Sidebar {
    background-color: #1E1E1E;
    border-right: 1px solid #333;
}
QPushButton {
    background-color: #2D2D2D;
    border: 1px solid #444;
    padding: 8px 15px;
    border-radius: 4px;
    color: #EEE;
}
QPushButton:hover {
    background-color: #3D3D3D;
    border-color: #00F0FF;
}
QPushButton#PrimaryBtn {
    background-color: #00F0FF;
    color: #000;
    font-weight: bold;
}
QPushButton#PrimaryBtn:hover {
    background-color: #00D0DD;
}
QLineEdit {
    background-color: #2D2D2D;
    border: 1px solid #444;
    padding: 8px;
    border-radius: 4px;
    color: #FFF;
}
QTableWidget {
    background-color: #1E1E1E;
    gridline-color: #333;
    border: none;
    color: #EEE;
}
QHeaderView::section {
    background-color: #2D2D2D;
    color: #00F0FF;
    padding: 5px;
    border: 1px solid #333;
}
QLabel#Logo {
    color: #00F0FF;
    font-size: 24px;
    font-weight: bold;
    margin-bottom: 20px;
}
QListWidget {
    border: none;
    outline: none;
}
QListWidget::item {
    padding: 10px;
}
QListWidget::item:selected {
    background-color: #2D2D2D;
    color: #00F0FF;
    border-left: 3px solid #00F0FF;
}
"""

class LoginWindow(QWidget):
    def __init__(self, db, on_success):
        super().__init__()
        self.db = db
        self.on_success = on_success
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("PHANTOM MDM TOOL PRO - Login")
        self.setFixedSize(400, 500)
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logo = QLabel("PHANTOM MDM")
        logo.setObjectName("Logo")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo)

        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Usuário")
        layout.addWidget(self.user_input)

        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Senha")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.pass_input)

        login_btn = QPushButton("ENTRAR")
        login_btn.setObjectName("PrimaryBtn")
        login_btn.clicked.connect(self.handle_login)
        layout.addWidget(login_btn)

        self.setLayout(layout)

    def handle_login(self):
        username = self.user_input.text()
        password = self.pass_input.text()

        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key='admin_username'")
        stored_user = cursor.fetchone()[0]
        cursor.execute("SELECT value FROM settings WHERE key='admin_password'")
        stored_pass = cursor.fetchone()[0]
        conn.close()

        if username == stored_user and bcrypt.checkpw(password.encode('utf-8'), stored_pass.encode('utf-8')):
            self.on_success()
        else:
            QMessageBox.critical(self, "Erro", "Usuário ou senha inválidos")

class MainWindow(QMainWindow):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.adb = ADBManager()
        self.profiles = ProfileManager(db)
        self.logs = LogsManager(db)
        self.current_user = "admin"
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("PHANTOM MDM TOOL PRO")
        self.resize(1100, 700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(sidebar)
        
        logo = QLabel("PHANTOM")
        logo.setObjectName("Logo")
        sidebar_layout.addWidget(logo)

        self.nav_list = QListWidget()
        self.nav_list.addItems(["Dashboard", "DNS", "App Blocker", "Logs", "Settings"])
        self.nav_list.currentRowChanged.connect(self.switch_tab)
        sidebar_layout.addWidget(self.nav_list)
        
        sidebar_layout.addStretch()
        main_layout.addWidget(sidebar)

        # Content Area
        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack)

        # Add Tabs
        self.stack.addWidget(DashboardTab(self))
        self.stack.addWidget(DNSTab(self))
        self.stack.addWidget(AppBlockerTab(self))
        self.stack.addWidget(LogsTab(self))
        
        # Settings Tab (Placeholder)
        settings_tab = QWidget()
        settings_layout = QVBoxLayout(settings_tab)
        settings_layout.addWidget(QLabel("Configurações do Sistema"))
        self.stack.addWidget(settings_tab)

    def switch_tab(self, index):
        self.stack.setCurrentIndex(index)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    
    db = Database()
    
    def show_main():
        login.close()
        window.show()

    window = MainWindow(db)
    login = LoginWindow(db, show_main)
    login.show()
    
    sys.exit(app.exec())

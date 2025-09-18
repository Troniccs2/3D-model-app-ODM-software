# my_account.py

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QGridLayout
from PyQt5.QtCore import Qt, pyqtSignal

class MyAccountPage(QWidget):
    """
    A page for users to view and manage their account information.
    """
    
    # Signal to be used if you want to implement a 'Back' button, for example
    # back_to_home_signal = pyqtSignal() 
    
    def __init__(self, parent=None, db_manager=None, user_id=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.user_id = user_id
        
        self.setStyleSheet("""
            QWidget {
                background-color: rgb(15, 25, 45); /* Main background color */
                color: white;
                font-family: Arial, sans-serif;
            }
            QLabel#Title {
                font-size: 24pt;
                font-weight: bold;
                color: rgb(0, 170, 255);
                margin-bottom: 20px;
            }
            QLabel {
                font-size: 12pt;
            }
            QLineEdit {
                background-color: rgb(30, 45, 65);
                border: 1px solid rgb(0, 120, 215);
                padding: 5px;
                font-size: 11pt;
            }
            QPushButton {
                background-color: rgb(0, 120, 215);
                color: white;
                border: none;
                padding: 10px;
                font-size: 12pt;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: rgb(0, 140, 235);
            }
        """)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignTop | Qt.AlignCenter)
        self.main_layout.setContentsMargins(50, 50, 50, 50)
        
        title_label = QLabel("My Account")
        title_label.setObjectName("Title")
        self.main_layout.addWidget(title_label, alignment=Qt.AlignCenter)
        
        # --- Account Info Section ---
        
        info_container = QWidget()
        info_layout = QGridLayout(info_container)
        info_layout.setContentsMargins(0, 20, 0, 20)
        info_layout.setSpacing(15)

        # 1. Email Display
        self.email_label = QLabel("Email:")
        self.email_value = QLabel("Loading...") # Will be updated with self.load_user_data()
        self.email_value.setStyleSheet("font-weight: bold; color: rgb(0, 255, 127);")
        
        # 2. Admin Status Display
        self.status_label = QLabel("Role:")
        self.status_value = QLabel("User")
        self.status_value.setStyleSheet("font-weight: bold; color: yellow;")

        info_layout.addWidget(self.email_label, 0, 0, Qt.AlignLeft)
        info_layout.addWidget(self.email_value, 0, 1, Qt.AlignLeft)
        info_layout.addWidget(self.status_label, 1, 0, Qt.AlignLeft)
        info_layout.addWidget(self.status_value, 1, 1, Qt.AlignLeft)

        # Add a stretch to keep content aligned to the left in the grid
        info_layout.setColumnStretch(2, 1)

        self.main_layout.addWidget(info_container, alignment=Qt.AlignHCenter)
        self.main_layout.addSpacing(30)
        
        # --- Password Change Section Placeholder ---
        
        change_pass_label = QLabel("Change Password (Placeholder)")
        change_pass_label.setStyleSheet("font-size: 16pt; font-weight: bold; color: rgb(255, 170, 0);")
        self.main_layout.addWidget(change_pass_label, alignment=Qt.AlignCenter)
        self.main_layout.addSpacing(10)
        
        # Placeholder Button
        change_pass_btn = QPushButton("Change Password")
        change_pass_btn.setFixedWidth(250)
        change_pass_btn.clicked.connect(lambda: print("Change Password functionality pending"))
        self.main_layout.addWidget(change_pass_btn, alignment=Qt.AlignCenter)

        self.main_layout.addStretch()

    def load_user_data(self):
        """Fetches and displays the current user's data."""
        if self.user_id and self.db_manager:
            user_data = self.db_manager.get_user_by_id(self.user_id)
            if user_data:
                self.email_value.setText(user_data.get('email', 'N/A'))
                role = "Administrator" if user_data.get('is_admin', False) else "Standard User"
                self.status_value.setText(role)
                self.status_value.setStyleSheet("font-weight: bold; color: rgb(255, 80, 80);" if user_data.get('is_admin', False) else "font-weight: bold; color: rgb(0, 255, 127);")
            else:
                self.email_value.setText("User Not Found")
                self.status_value.setText("N/A")
        else:
            self.email_value.setText("Not Logged In")
            self.status_value.setText("N/A")

    # Important: Update the user_id when navigating to this page
    def update_user_id(self, user_id):
        self.user_id = user_id
        self.load_user_data()
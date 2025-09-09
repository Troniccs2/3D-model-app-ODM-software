# In admin_page/admin_page_logic.py

import sys
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QLineEdit, QMessageBox, QHBoxLayout
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

class AdminPage(QWidget):
    def __init__(self, parent=None, db_manager=None):
        super().__init__(parent)
        self.db_manager = db_manager # Store the db_manager instance
        
        self.layout = QVBoxLayout(self)
        self.layout.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("background-color: rgb(15, 25, 45); color: rgb(200, 220, 255);")
        
        title_label = QLabel("Admin Dashboard")
        title_label.setFont(QFont("Arial", 48, QFont.Bold))
        title_label.setStyleSheet("color: white;")
        self.layout.addWidget(title_label, alignment=Qt.AlignCenter)
        
        subtitle_label = QLabel("Welcome, Admin! Manage user roles below.")
        subtitle_label.setFont(QFont("Arial", 20))
        self.layout.addWidget(subtitle_label, alignment=Qt.AlignCenter)
        
        self.layout.addSpacing(40)
        
        # Admin Controls for Promoting Users
        self.admin_controls_layout = QHBoxLayout()
        self.admin_controls_layout.setAlignment(Qt.AlignCenter)
        
        self.user_label = QLabel("Username to Promote:")
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Enter username...")
        self.promote_button = QPushButton("Make Admin")
        self.promote_button.setStyleSheet("background-color: rgb(0, 120, 215); color: white; border-radius: 8px; padding: 10px;")
        
        self.admin_controls_layout.addWidget(self.user_label)
        self.admin_controls_layout.addWidget(self.user_input)
        self.admin_controls_layout.addWidget(self.promote_button)
        
        self.layout.addLayout(self.admin_controls_layout)
        
        self.promote_button.clicked.connect(self.promote_user)

    def promote_user(self):
        username = self.user_input.text().strip()
        if not username:
            QMessageBox.warning(self, "Invalid Input", "Please enter a username.")
            return

        user_data = self.db_manager.get_user(username)
        if not user_data:
            QMessageBox.critical(self, "User Not Found", f"No user found with the username '{username}'.")
            return
            
        if user_data['is_admin']:
            QMessageBox.information(self, "Status", f"'{username}' is already an admin.")
            return
            
        if self.db_manager.set_user_admin_status(user_data['id'], True):
            QMessageBox.information(self, "Success", f"'{username}' has been successfully promoted to admin!")
        else:
            QMessageBox.critical(self, "Error", "Failed to update user's admin status.")

        self.user_input.clear()
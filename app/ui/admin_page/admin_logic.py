# In admin_page/admin_page_logic.py

import sys
from PyQt5.QtWidgets import  (QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QLineEdit, 
    QMessageBox, QHBoxLayout, QTableWidget, QTableWidgetItem, QFrame)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

class AdminPage(QWidget):
    def __init__(self, parent=None, db_manager=None):
        super().__init__(parent)
        self.db_manager = db_manager

        
        self.layout = QVBoxLayout(self)
        self.layout.setAlignment(Qt.AlignTop)
        self.setStyleSheet("background-color: #f5f7fb; color: #2c3e50;")

       
        title_label = QLabel("AccidentScene3DModeler - Admin Dashboard")
        title_label.setFont(QFont("Arial", 20, QFont.Bold))
        title_label.setStyleSheet("color: #34495e; margin: 20px;")
        self.layout.addWidget(title_label, alignment=Qt.AlignCenter)

       
        self.add_overview_cards()

       
        self.add_activity_log()

       
        self.add_quick_actions()

    def add_overview_cards(self):
        card_layout = QHBoxLayout()

        # Need to connect the DB for this part, just added fakes. We can probably get the values based on the amount of users we have for the logins and such?
        
        users_card = self.create_card("1,245", "Total Users", "Registered accounts")
        models_card = self.create_card("870", "Total Models", "3D scenes generated")
        storage_card = self.create_card("1.5 TB", "Storage Used", "Across all models")

        card_layout.addWidget(users_card)
        card_layout.addWidget(models_card)
        card_layout.addWidget(storage_card)

        self.layout.addLayout(card_layout)

    def create_card(self, value, title, subtitle):
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 12px;
                border: 1px solid #dcdcdc;
            }
        """)
        vbox = QVBoxLayout(frame)
        val_label = QLabel(value)
        val_label.setFont(QFont("Arial", 24, QFont.Bold))
        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 14, QFont.Bold))
        sub_label = QLabel(subtitle)
        sub_label.setFont(QFont("Arial", 10))
        vbox.addWidget(val_label, alignment=Qt.AlignCenter)
        vbox.addWidget(title_label, alignment=Qt.AlignCenter)
        vbox.addWidget(sub_label, alignment=Qt.AlignCenter)
        return frame

    def add_activity_log(self):
        log_label = QLabel("Recent Activity Log")
        log_label.setFont(QFont("Arial", 16, QFont.Bold))
        log_label.setStyleSheet("margin-top: 30px; margin-bottom: 10px;")
        self.layout.addWidget(log_label)

        table = QTableWidget()
        table.setRowCount(6)
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["Timestamp", "Activity", "User", "Status"])
        table.horizontalHeader().setStretchLastSection(True)
        table.setStyleSheet("""
            QTableWidget {
                background: white;
                border-radius: 8px;
            }
            QHeaderView::section {
                background-color: #ecf0f1;
                font-weight: bold;
            }
        """)
        #Just connect to the actual db this is just for the current usage
        activities = [
            ("2024-07-26 14:30", "User John Doe uploaded new data", "John Doe", "Success"),
            ("2024-07-26 10:15", "Model 'Scene_A01' generation completed", "System", "Success"),
            ("2024-07-25 18:00", "Admin Jane Smith modified user roles", "Jane Smith", "Info"),
            ("2024-07-25 09:45", "Database backup initiated", "System", "Info"),
            ("2024-07-24 16:20", "Failed login attempt by Bot_User", "System", "Warning"),
            ("2024-07-24 11:30", "User Alice B. deleted their account", "Alice B.", "Destructive"),
        ]

        for row, (time, act, user, status) in enumerate(activities):
            table.setItem(row, 0, QTableWidgetItem(time))
            table.setItem(row, 1, QTableWidgetItem(act))
            table.setItem(row, 2, QTableWidgetItem(user))
            table.setItem(row, 3, QTableWidgetItem(status))

        self.layout.addWidget(table)

    def add_quick_actions(self):
        quick_label = QLabel("Quick Actions")
        quick_label.setFont(QFont("Arial", 16, QFont.Bold))
        quick_label.setStyleSheet("margin-top: 30px; margin-bottom: 10px;")
        self.layout.addWidget(quick_label)

        button_layout = QHBoxLayout()
        view_models_btn = QPushButton("View All Models")
        manage_users_btn = QPushButton("Manage All Users")

        for btn in [view_models_btn, manage_users_btn]:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border-radius: 10px;
                    padding: 12px 24px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
            """)

        button_layout.addWidget(view_models_btn)
        button_layout.addWidget(manage_users_btn)
        self.layout.addLayout(button_layout)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = AdminPage()
    win.resize(1000, 700)
    win.show()
    sys.exit(app.exec_())
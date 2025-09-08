import sys
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtCore import Qt, pyqtSignal

class HomePage(QWidget):
    # Signals to navigate to other pages
    goto_viewer_signal = pyqtSignal()
    goto_saved_models_signal = pyqtSignal()
    goto_login_signal = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("background-color: rgb(15, 25, 45); color: rgb(200, 220, 255);")

        # Title and Subtitle Labels
        title_label = QLabel("Welcome to the Home Page!")
        title_label.setFont(QFont("Arial", 48, QFont.Bold))
        title_label.setStyleSheet("color: white;")
        self.layout.addWidget(title_label, alignment=Qt.AlignCenter)

        subtitle_label = QLabel("You have successfully logged in.")
        subtitle_label.setFont(QFont("Arial", 20))
        self.layout.addWidget(subtitle_label, alignment=Qt.AlignCenter)

        self.layout.addSpacing(50)

        # Container for the new buttons
        button_container = QHBoxLayout()
        button_container.setAlignment(Qt.AlignCenter)

        # 3D Viewer button
        self.btn_open_viewer = QPushButton("Open 3D Viewer")
        self.btn_open_viewer.setFont(QFont("Arial", 22, QFont.Bold))
        self.btn_open_viewer.setFixedSize(300, 60)
        self.btn_open_viewer.setStyleSheet("background-color: rgb(0, 120, 215); color: white; border-radius: 8px;")
        
        # Saved Models button
        self.btn_open_saved = QPushButton("View Saved Models")
        self.btn_open_saved.setFont(QFont("Arial", 22, QFont.Bold))
        self.btn_open_saved.setFixedSize(300, 60)
        self.btn_open_saved.setStyleSheet("background-color: rgb(0, 120, 215); color: white; border-radius: 8px;")

        # Logout button
        self.btn_logout = QPushButton("Logout")
        self.btn_logout.setFont(QFont("Arial", 22, QFont.Bold))
        self.btn_logout.setFixedSize(300, 60)
        self.btn_logout.setStyleSheet("background-color: rgb(220, 80, 80); color: white; border-radius: 8px;")

        # Add buttons to the container layout
        button_container.addWidget(self.btn_open_viewer)
        button_container.addWidget(self.btn_open_saved)
        self.layout.addLayout(button_container)
        self.layout.addSpacing(20)
        self.layout.addWidget(self.btn_logout, alignment=Qt.AlignCenter)

        # Connect the buttons to the navigation signals
        self.btn_open_viewer.clicked.connect(self.goto_viewer_signal.emit)
        self.btn_open_saved.clicked.connect(self.goto_saved_models_signal.emit)
        self.btn_logout.clicked.connect(self.goto_login_signal.emit)
import sys
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtCore import Qt, pyqtSignal

class HomePage(QWidget):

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

        subtitle_label = QLabel("Use the navigation bar above to get started.")
        subtitle_label.setFont(QFont("Arial", 20))
        self.layout.addWidget(subtitle_label, alignment=Qt.AlignCenter)
        
        self.layout.addStretch()
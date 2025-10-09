import sys
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QFrame
from PyQt5.QtGui import QFont, QPixmap
from PyQt5.QtCore import Qt, pyqtSignal


class HomePage(QWidget):

    viewer_clicked = pyqtSignal()
    saved_models_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        # Make sure this widget never paints an opaque background
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent; color: #E8F0FF;")

        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignTop)
        main_layout.setContentsMargins(24, 16, 24, 24)
        main_layout.setSpacing(24)

        # Top “hero” panel (translucent so the global background shows through)
        top_frame = QFrame()
        top_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(0, 0, 0, 0.45);
                border: 1px solid rgba(255,255,255,0.10);
                border-radius: 14px;
                padding: 36px;
            }
        """)
        top_layout = QVBoxLayout(top_frame)
        top_layout.setAlignment(Qt.AlignCenter)

        title = QLabel("Welcome to the Home Page!")
        title.setFont(QFont("Arial", 28, QFont.Bold))
        title.setStyleSheet("color: #4CB3FF; background: transparent;")
        top_layout.addWidget(title)

        desc = QLabel("Choose one of the options below to get started.")
        desc.setFont(QFont("Arial", 14))
        desc.setStyleSheet("color: #DDE8FF; background: transparent;")
        desc.setAlignment(Qt.AlignCenter)
        top_layout.addWidget(desc)

        main_layout.addWidget(top_frame)

        # Card row (two translucent cards)
        row = QHBoxLayout()
        row.setAlignment(Qt.AlignCenter)
        row.setSpacing(24)

        card_style = """
            QFrame {
                background-color: rgba(0, 0, 0, 0.38);
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 14px;
            }
            QLabel { background: transparent; color: #EAF2FF; }
            QPushButton {
                background-color: #0078D7; color: white; border-radius: 10px;
                padding: 10px 18px; font-weight: 600;
            }
            QPushButton:hover { background-color: #1E90FF; }
        """

        # Left card
        left = QFrame()
        left.setStyleSheet(card_style)
        left_layout = QHBoxLayout(left)
        left_layout.setContentsMargins(16, 16, 16, 16)
        left_layout.setSpacing(16)

        left_text = QFrame()
        left_text.setStyleSheet("background: transparent;")
        lt = QVBoxLayout(left_text)
        lt.setAlignment(Qt.AlignCenter)
        lt.setSpacing(10)

        add_title = QLabel("Add New Model")
        add_title.setFont(QFont("Arial", 16, QFont.Bold))
        lt.addWidget(add_title)

        add_desc = QLabel("Create a new 3D model by uploading your images or video")
        add_desc.setFont(QFont("Arial", 10))
        add_desc.setWordWrap(True)
        add_desc.setAlignment(Qt.AlignCenter)
        lt.addWidget(add_desc)

        add_btn = QPushButton("Add")
        add_btn.setFont(QFont("Arial", 12))
        add_btn.clicked.connect(self.viewer_clicked.emit)
        lt.addWidget(add_btn, alignment=Qt.AlignCenter)

        left_layout.addWidget(left_text, 1)

        left_img = QLabel()
        left_img.setStyleSheet("background: transparent;")
        left_img.setPixmap(QPixmap("home_page/images/Castle.png").scaled(200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        left_layout.addWidget(left_img)

        row.addWidget(left)

        # Right card
        right = QFrame()
        right.setStyleSheet(card_style)
        right_layout = QHBoxLayout(right)
        right_layout.setContentsMargins(16, 16, 16, 16)
        right_layout.setSpacing(16)

        right_text = QFrame()
        right_text.setStyleSheet("background: transparent;")
        rt = QVBoxLayout(right_text)
        rt.setAlignment(Qt.AlignCenter)
        rt.setSpacing(10)

        view_title = QLabel("View all Models")
        view_title.setFont(QFont("Arial", 16, QFont.Bold))
        rt.addWidget(view_title)

        view_desc = QLabel("View all your previous models created")
        view_desc.setFont(QFont("Arial", 10))
        view_desc.setWordWrap(True)
        view_desc.setAlignment(Qt.AlignCenter)
        rt.addWidget(view_desc)

        view_btn = QPushButton("View")
        view_btn.setFont(QFont("Arial", 12))
        view_btn.clicked.connect(self.saved_models_clicked.emit)
        rt.addWidget(view_btn, alignment=Qt.AlignCenter)

        right_layout.addWidget(right_text, 1)

        right_img = QLabel()
        right_img.setStyleSheet("background: transparent;")
        right_img.setPixmap(QPixmap("home_page/images/Arm.png").scaled(200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        right_layout.addWidget(right_img)

        row.addWidget(right)

        main_layout.addLayout(row)



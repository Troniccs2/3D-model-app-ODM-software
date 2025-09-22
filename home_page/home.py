import sys
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QFrame
from PyQt5.QtGui import QFont, QColor, QPixmap
from PyQt5.QtCore import Qt, pyqtSignal

class HomePage(QWidget):

    viewer_clicked = pyqtSignal()
    saved_models_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: rgb(15, 25, 45); color: rgb(200, 220, 255);")

        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignTop)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(15)

        # Top Section (Welcoming Text)
        top_frame = QFrame()
        top_frame.setFrameShape(QFrame.StyledPanel)
        top_frame.setStyleSheet("background-color: rgb(15, 25, 45); padding: 50px; border: none;")
        top_layout = QVBoxLayout(top_frame)
        top_layout.setAlignment(Qt.AlignCenter)
        
        # Welcoming Text
        welcome_title = QLabel("Welcome to the Home Page!")
        welcome_title.setFont(QFont("Arial", 24, QFont.Bold))
        welcome_title.setStyleSheet("color: #3498db;")
        top_layout.addWidget(welcome_title)
        
        # Welcoming Description
        welcome_desc = QLabel("Choose one of the options below to get started.")
        welcome_desc.setFont(QFont("Arial", 14))
        welcome_desc.setStyleSheet("color: rgb(200, 220, 255);")
        top_layout.addWidget(welcome_desc)
        
        main_layout.addWidget(top_frame)

        # Bottom Section (Two Card Containers)
        bottom_layout = QHBoxLayout()
        bottom_layout.setAlignment(Qt.AlignCenter)
        bottom_layout.setSpacing(20)

        # Left Card (Add New Model)
        left_card = QFrame()
        left_card.setFrameShape(QFrame.StyledPanel)
        left_card.setStyleSheet("background-color: rgb(150, 150, 180); border: 2px solid rgb(120, 120, 150);")
        left_card_layout = QHBoxLayout(left_card)
        
        # Left Text/Button Section
        left_text_button_frame = QFrame()
        left_text_button_frame.setStyleSheet("background-color: rgb(135, 180, 255); border: none; padding: 10px;")
        left_text_button_layout = QVBoxLayout(left_text_button_frame)
        left_text_button_layout.setAlignment(Qt.AlignCenter)
        left_text_button_layout.setSpacing(10)
        
        # Add New Model Text
        add_model_title = QLabel("Add New Model")
        add_model_title.setFont(QFont("Arial", 14, QFont.Bold))
        add_model_title.setAlignment(Qt.AlignCenter)
        add_model_title.setStyleSheet("color: black;")
        left_text_button_layout.addWidget(add_model_title)

        # Add New Model Description
        add_model_desc = QLabel("Create a new 3D model by uploading your images or video")
        add_model_desc.setFont(QFont("Arial", 10))
        add_model_desc.setAlignment(Qt.AlignCenter)
        add_model_desc.setStyleSheet("color: #444;")
        add_model_desc.setWordWrap(True)
        left_text_button_layout.addWidget(add_model_desc)

        # Add New Model Button
        add_model_button = QPushButton("Add")
        add_model_button.setFont(QFont("Arial", 12))
        add_model_button.setStyleSheet("background-color: rgb(0, 120, 215); color: white; border-radius: 5px; padding: 10px;")
        add_model_button.clicked.connect(self.viewer_clicked.emit)
        left_text_button_layout.addWidget(add_model_button, alignment=Qt.AlignCenter)
        
        left_card_layout.addWidget(left_text_button_frame)
        
        # Left Image Section
        left_image_label = QLabel()
        left_image_label.setStyleSheet("background-color: rgb(25, 40, 55); border: none;")
        # A placeholder for an actual image
        left_image_label.setPixmap(QPixmap("home_page/images/Castle.png").scaled(200, 200, Qt.KeepAspectRatio))
        left_card_layout.addWidget(left_image_label)
        
        bottom_layout.addWidget(left_card)
        
        # Right Card (View All Models)
        right_card = QFrame()
        right_card.setFrameShape(QFrame.StyledPanel)
        right_card.setStyleSheet("background-color: rgb(150, 150, 180); border: 2px solid rgb(120, 120, 150);")
        right_card_layout = QHBoxLayout(right_card)
        
        # Right Text/Button Section
        right_text_button_frame = QFrame()
        right_text_button_frame.setStyleSheet("background-color: rgb(135, 180, 255); border: none; padding: 10px;")
        right_text_button_layout = QVBoxLayout(right_text_button_frame)
        right_text_button_layout.setAlignment(Qt.AlignCenter)
        right_text_button_layout.setSpacing(10)
        
        # View All Models Text
        view_models_title = QLabel("View all Models")
        view_models_title.setFont(QFont("Arial", 14, QFont.Bold))
        view_models_title.setAlignment(Qt.AlignCenter)
        view_models_title.setStyleSheet("color: black;")
        right_text_button_layout.addWidget(view_models_title)

        # View All Models Description
        view_models_desc = QLabel("View all your previous models created")
        view_models_desc.setFont(QFont("Arial", 10))
        view_models_desc.setAlignment(Qt.AlignCenter)
        view_models_desc.setStyleSheet("color: #444;")
        view_models_desc.setWordWrap(True)
        right_text_button_layout.addWidget(view_models_desc)

        # View All Models Button
        view_models_button = QPushButton("View")
        view_models_button.setFont(QFont("Arial", 12))
        view_models_button.setStyleSheet("background-color: rgb(0, 120, 215); color: white; border-radius: 5px; padding: 10px;")
        view_models_button.clicked.connect(self.saved_models_clicked.emit)
        right_text_button_layout.addWidget(view_models_button, alignment=Qt.AlignCenter)
        
        right_card_layout.addWidget(right_text_button_frame)
        
        # Right Image Section
        right_image_label = QLabel()
        right_image_label.setStyleSheet("background-color: rgb(25, 40, 55); border: none;")
        # A placeholder for an actual image
        right_image_label.setPixmap(QPixmap("home_page/images/Arm.png").scaled(200, 200, Qt.KeepAspectRatio))
        right_card_layout.addWidget(right_image_label)
        
        bottom_layout.addWidget(right_card)
        
        main_layout.addLayout(bottom_layout)

import os
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

class DragDropBox(QWidget):
    """
    A custom QWidget that acts as a drag-and-drop target for a single folder,
    with an option for manual browsing.
    """
    folder_dropped = pyqtSignal(str)
    browse_clicked = pyqtSignal()

    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setMinimumSize(300, 150)
        self.setStyleSheet("""
            QWidget {
                border: 2px dashed #999999;
                border-radius: 15px;
                background-color: #333333;
                color: white;
            }
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(5)
        
        self.title_label = QLabel(title)
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.title_label.setStyleSheet("color: #4a90e2;")

        self.path_label = QLabel("Drag & Drop Folder Here")
        self.path_label.setAlignment(Qt.AlignCenter)
        self.path_label.setFont(QFont("Arial", 10))
        self.path_label.setStyleSheet("color: #a0a0a0;")
        
        browse_button = QPushButton("Browse")
        browse_button.setFixedSize(100, 30)
        browse_button.setStyleSheet("""
            QPushButton {
                background-color: #4a90e2;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5aa1f9;
            }
        """)
        browse_button.clicked.connect(self.browse_clicked.emit)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(browse_button)
        button_layout.addStretch()

        main_layout.addStretch()
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.path_label)
        main_layout.addLayout(button_layout)
        main_layout.addStretch()

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls() and len(event.mimeData().urls()) == 1:
            url = event.mimeData().urls()[0]
            if url.isLocalFile() and os.path.isdir(url.toLocalFile()):
                event.acceptProposedAction()
                self.setStyleSheet("""
                    QWidget {
                        border: 2px solid #5aa1f9;
                        border-radius: 15px;
                        background-color: #444444;
                        color: white;
                    }
                """)
    
    def dragLeaveEvent(self, event):
        self.setStyleSheet("""
            QWidget {
                border: 2px dashed #999999;
                border-radius: 15px;
                background-color: #333333;
                color: white;
            }
        """)

    def dropEvent(self, event):
        file_path = event.mimeData().urls()[0].toLocalFile()
        self.folder_dropped.emit(file_path)
        self.setStyleSheet("""
            QWidget {
                border: 2px dashed #999999;
                border-radius: 15px;
                background-color: #333333;
                color: white;
            }
        """)

    def set_status_text(self, text, is_error=False):
        self.path_label.setText(text)
        if is_error:
            self.path_label.setStyleSheet("color: #ff5050;")
        else:
            self.path_label.setStyleSheet("color: #a0a0a0;")
# saved_models_page/saved_models_ui.py

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QListWidget, QPushButton,
    QHBoxLayout, QMessageBox, QFrame
)
from PyQt5.QtCore import Qt


class SavedModelsUI(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Saved Models")
        self.setMinimumSize(600, 400)
        self.setStyleSheet("""
            QWidget {
                background-color: #1E1E2E;
                color: #FFFFFF;
                font-family: Segoe UI, sans-serif;
            }
            QLabel {
                font-size: 22px;
                font-weight: bold;
            }
            QListWidget {
                background-color: #2C2C3E;
                border: 1px solid #3E3E50;
                border-radius: 8px;
                padding: 6px;
                font-size: 14px;
            }
            QListWidget::item {
                padding: 10px;
                border-bottom: 1px solid #3E3E50;
            }
            QListWidget::item:selected {
                background-color: #0078D7;
                color: white;
                border-radius: 4px;
            }
            QPushButton {
                background-color: #0078D7;
                border: none;
                color: white;
                font-weight: 500;
                padding: 10px 18px;
                border-radius: 6px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #3399FF;
            }
            QPushButton:pressed {
                background-color: #005A9E;
            }
        """)

        layout = QVBoxLayout(self)

        # Title
        title = QLabel("📂 Saved 3D Models")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Divider line
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setFrameShadow(QFrame.Sunken)
        divider.setStyleSheet("color: #3E3E50;")
        layout.addWidget(divider)

        # List of saved models
        self.model_list = QListWidget()
        layout.addWidget(self.model_list, stretch=1)

        # Buttons at the bottom
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)

        self.btn_view = QPushButton("👁 View")
        self.btn_delete = QPushButton("🗑 Delete")
        self.btn_refresh = QPushButton("🔄 Refresh")

        for b in (self.btn_view, self.btn_delete, self.btn_refresh):
            btn_layout.addWidget(b)

        layout.addLayout(btn_layout)

        # Example actions (placeholders)
        self.btn_view.clicked.connect(self.view_model)
        self.btn_delete.clicked.connect(self.delete_model)
        self.btn_refresh.clicked.connect(self.refresh_models)

        # Demo list (remove later when real data comes in)
        self.load_models(["House_Model.obj", "Car_3D.stl", "Tree_Scan.ply"])

    def load_models(self, model_names):
        """Call this with a list of saved model names (strings)."""
        self.model_list.clear()
        self.model_list.addItems(model_names)

    def view_model(self):
        current = self.model_list.currentItem()
        if not current:
            QMessageBox.warning(self, "No Selection", "Please select a model first.")
            return
        QMessageBox.information(self, "View", f"Would open model: {current.text()}")

    def delete_model(self):
        current = self.model_list.currentItem()
        if not current:
            QMessageBox.warning(self, "No Selection", "Please select a model first.")
            return
        QMessageBox.information(self, "Delete", f"Would delete model: {current.text()}")

    def refresh_models(self):
        QMessageBox.information(self, "Refresh", "Would refresh the saved models list.")


# Standalone run test
if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication
    import sys
    app = QApplication(sys.argv)
    win = SavedModelsUI()
    win.show()
    sys.exit(app.exec_())

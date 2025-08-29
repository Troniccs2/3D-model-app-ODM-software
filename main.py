import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QStackedWidget, QWidget, QVBoxLayout, QLabel, QPushButton
from PyQt5.QtCore import Qt
from viewer_logic import GLBViewerApp
from saved_models_logic import SavedModelsPage

# Placeholder for the future Home Page
class PlaceholderHomePage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.label = QLabel("Placeholder for Home Page")
        self.label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.label)
        
        self.btn_open_viewer = QPushButton("Open Main Viewer")
        self.btn_open_saved = QPushButton("Open Saved Models")
        
        self.layout.addWidget(self.btn_open_viewer)
        self.layout.addWidget(self.btn_open_saved)

# Main application window
class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("3D Model Viewer")
        self.setGeometry(100, 100, 1200, 800)

        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        
        self.show_home_page()

    def show_home_page(self):
        self.clear_current_page()
        self.home_page = PlaceholderHomePage()
        self.home_page.btn_open_viewer.clicked.connect(self.show_viewer_page)
        self.home_page.btn_open_saved.clicked.connect(self.show_saved_models_page)
        self.stacked_widget.addWidget(self.home_page)
        self.stacked_widget.setCurrentWidget(self.home_page)

    def show_viewer_page(self):
        self.clear_current_page()
        self.viewer_page = GLBViewerApp()
        self.viewer_page.btn_home.clicked.connect(self.show_home_page)
        self.viewer_page.open_saved_models_button.clicked.connect(self.show_saved_models_page)
        self.stacked_widget.addWidget(self.viewer_page)
        self.stacked_widget.setCurrentWidget(self.viewer_page)

    def show_saved_models_page(self):
        self.clear_current_page()
        self.saved_models_page = SavedModelsPage()
        self.saved_models_page.btn_home.clicked.connect(self.show_home_page)
        self.saved_models_page.btn_back_to_viewer.clicked.connect(self.show_viewer_page)
        self.stacked_widget.addWidget(self.saved_models_page)
        self.stacked_widget.setCurrentWidget(self.saved_models_page)
        self.saved_models_page.refresh_model_blocks()

    def clear_current_page(self):
        if self.stacked_widget.count() > 0:
            current_page = self.stacked_widget.currentWidget()
            if hasattr(current_page, 'viewer') and current_page.viewer is not None:
                current_page.viewer.close()
            self.stacked_widget.removeWidget(current_page)
            current_page.deleteLater()

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    app = QApplication(sys.argv)
    
    main_window = MainWindow()
    main_window.show()
    
    sys.exit(app.exec_())
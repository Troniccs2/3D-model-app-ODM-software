import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QStackedWidget, QMessageBox
from PyQt5.QtCore import Qt, QTimer, QCoreApplication

from db_manager import DBManager
from pages import WelcomePage, LoginPage, SignupPage
from home_page.home import HomePage
from viewer_page.viewer_logic import GLBViewerApp
from saved_models_page.saved_models_logic import SavedModelsPage

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("accidentsScene3DModeler")
        self.setGeometry(100, 100, 1000, 800)
        self.setStyleSheet("background-color: rgb(15, 25, 45);")
        
        self.user_id = None

        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        
        try:
            self.db_manager = DBManager()
        except Exception as e:
            QMessageBox.critical(self, "Database Connection Error", 
                                 f"Failed to connect to the database.\n\nError: {e}")
            sys.exit(1)
            
        self.welcome_page = WelcomePage(self)
        self.login_page = LoginPage(self, self.db_manager)
        self.signup_page = SignupPage(self, self.db_manager)
        
        self.home_page = None
        self.viewer_page = None
        self.saved_models_page = None
        
        self.stacked_widget.addWidget(self.welcome_page)
        self.stacked_widget.addWidget(self.login_page)
        self.stacked_widget.addWidget(self.signup_page)
        
        self.welcome_page.goto_login_signal.connect(self.go_to_login)
        self.welcome_page.goto_signup_signal.connect(self.go_to_signup)
        
        self.login_page.goto_signup_signal.connect(self.go_to_signup)
        self.login_page.goto_home_signal.connect(self.go_to_home)
        
        self.signup_page.goto_login_signal.connect(self.go_to_login)
        self.signup_page.signup_successful_signal.connect(self.go_to_home)
        
        self.go_to_welcome()

    def go_to_welcome(self):
        self.stacked_widget.setCurrentWidget(self.welcome_page)

    def go_to_login(self):
        self.stacked_widget.setCurrentWidget(self.login_page)

    def go_to_signup(self):
        self.stacked_widget.setCurrentWidget(self.signup_page)

    def go_to_home(self, user_id):
        self.user_id = user_id
        
        if not self.home_page:
            self.home_page = HomePage(self)
            self.stacked_widget.addWidget(self.home_page)
            self.home_page.goto_login_signal.connect(self.go_to_login)
            self.home_page.goto_viewer_signal.connect(self.go_to_viewer)
            self.home_page.goto_saved_models_signal.connect(self.go_to_saved_models)

        if not self.viewer_page:
            self.viewer_page = GLBViewerApp(self, db_manager=self.db_manager, user_id=self.user_id)
            self.stacked_widget.addWidget(self.viewer_page)
            self.viewer_page.goto_home_signal.connect(self.go_to_home_from_viewer)
            self.viewer_page.goto_saved_models_signal.connect(self.go_to_saved_models)

        if not self.saved_models_page:
            self.saved_models_page = SavedModelsPage(self, db_manager=self.db_manager, user_id=self.user_id)
            self.stacked_widget.addWidget(self.saved_models_page)
            self.saved_models_page.goto_home_signal.connect(self.go_to_home_from_viewer)
            
        self.stacked_widget.setCurrentWidget(self.home_page)

    def go_to_viewer(self):
        self.stacked_widget.setCurrentWidget(self.viewer_page)

    def go_to_saved_models(self):
        self.stacked_widget.setCurrentWidget(self.saved_models_page)
    
    def go_to_home_from_viewer(self):
        self.stacked_widget.setCurrentWidget(self.home_page)

    def closeEvent(self, event):
        if self.db_manager:
            self.db_manager.close()
        event.accept()

if __name__ == '__main__':
    QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
import sys
import os
import bcrypt

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QStackedWidget, QMessageBox,
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QMenu, QAction
)
from PyQt5.QtCore import Qt, QCoreApplication, pyqtSignal

# NOTE: Assumes these modules are available in your project structure
# Ensure your imports match your file structure:
from db_manager import DBManager
from pages import WelcomePage, LoginPage, SignupPage
from home_page.home import HomePage
from viewer_page.viewer_logic import GLBViewerApp
from saved_models_page.saved_models_logic import SavedModelsPage
from admin_page.admin_logic import AdminPage
# CORRECTED IMPORT: Reflects the file now being in the myAccountPage folder
from myAccountPage.my_account import MyAccountPage 

# Corrected path for imports (Necessary if running from a parent directory)
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


class NavBar(QWidget):
    home_clicked = pyqtSignal()
    viewer_clicked = pyqtSignal()
    saved_models_clicked = pyqtSignal()
    admin_clicked = pyqtSignal()
    
    def __init__(self, parent=None, email="User", is_admin=False):
        super().__init__(parent)
        self.email = email
        self.is_admin = is_admin
        self.setFixedHeight(50)
        self.setStyleSheet("background-color: rgb(30, 45, 65);")
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(15)

        # Navigation Buttons
        btn_home = QPushButton("Home")
        btn_viewer = QPushButton("Viewer") 
        btn_saved = QPushButton("Saved Models") 
        
        btn_home.setFixedWidth(120)
        btn_viewer.setFixedWidth(120) 
        btn_saved.setFixedWidth(120) 
        
        btn_home.setStyleSheet("background-color: rgb(0, 120, 215); color: white; border: none; padding: 8px;")
        btn_viewer.setStyleSheet("background-color: rgb(0, 120, 215); color: white; border: none; padding: 8px;") 
        btn_saved.setStyleSheet("background-color: rgb(0, 120, 215); color: white; border: none; padding: 8px;") 

        btn_home.clicked.connect(self.home_clicked.emit)
        btn_viewer.clicked.connect(self.viewer_clicked.emit) 
        btn_saved.clicked.connect(self.saved_models_clicked.emit) 
        
        layout.addWidget(btn_home)
        layout.addWidget(btn_viewer) 
        layout.addWidget(btn_saved) 

        if self.is_admin:
            btn_admin = QPushButton("Admin")
            btn_admin.setFixedWidth(120)
            btn_admin.setStyleSheet("background-color: rgb(215, 120, 0); color: white; border: none; padding: 8px;")
            btn_admin.clicked.connect(self.admin_clicked.emit)
            layout.addWidget(btn_admin)
            
        layout.addStretch()

        self.profile_button = QPushButton(self.email)
        self.profile_button.setFixedWidth(150)
        self.profile_button.setStyleSheet("background-color: transparent; color: white; border: 1px solid white; padding: 8px;")
        
        self.profile_menu = QMenu(self)
        self.profile_menu.setStyleSheet("""
            QMenu {
                background-color: rgb(40, 55, 75);
                color: white;
                border: 1px solid gray;
            }
            QMenu::item {
                padding: 5px 20px;
            }
            QMenu::item:selected {
                background-color: rgb(0, 120, 215);
            }
        """)

        self.account_action = QAction("My Account", self)
        self.logout_action = QAction("Logout", self)

        self.profile_menu.addAction(self.account_action)
        self.profile_menu.addAction(self.logout_action)

        self.profile_button.setMenu(self.profile_menu)
        
        layout.addWidget(self.profile_button)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("accidentsScene3DModeler")
        self.setGeometry(100, 100, 1000, 800)
        self.setStyleSheet("background-color: rgb(15, 25, 45);")
        
        self.user_id = None
        self.user_email = "User"
        self.is_admin = False

        self.main_layout = QVBoxLayout()
        self.central_widget = QWidget()
        self.central_widget.setLayout(self.main_layout)
        self.setCentralWidget(self.central_widget)

        self.nav_bar = None
        
        self.stacked_widget = QStackedWidget()
        self.main_layout.addWidget(self.stacked_widget)
        
        try:
            self.db_manager = DBManager()
        except Exception as e:
            QMessageBox.critical(self, "Database Connection Error", 
                                f"Failed to connect to the database.\n\nError: {e}")
            sys.exit(1)
        
        # Setup admin user if none exists
        if not self.db_manager.get_user("admin@example.com"):
            password_to_hash = "adminpass".encode('utf-8')
            hashed_password = bcrypt.hashpw(password_to_hash, bcrypt.gensalt()).decode('utf-8')
            self.db_manager.create_user("admin@example.com", hashed_password, 1)
        
        user_to_promote = self.db_manager.get_user("admin@example.com")
        if user_to_promote and not user_to_promote.get('is_admin', False):
            self.db_manager.set_user_admin_status(user_to_promote['id'], True)
            
        self.welcome_page = WelcomePage(self)
        self.login_page = LoginPage(self, self.db_manager)
        self.signup_page = SignupPage(self, self.db_manager)
        
        self.home_page = None
        self.viewer_page = None
        self.saved_models_page = None
        self.admin_page = None
        self.my_account_page = None # Variable initialized to None
        
        self.stacked_widget.addWidget(self.welcome_page)
        self.stacked_widget.addWidget(self.login_page)
        self.stacked_widget.addWidget(self.signup_page)
        
        self.welcome_page.goto_login_signal.connect(self.go_to_login)
        self.welcome_page.goto_signup_signal.connect(self.go_to_signup)
        
        self.login_page.goto_signup_signal.connect(self.go_to_signup)
        self.login_page.goto_home_signal.connect(self.go_to_home)
        
        self.signup_page.signup_successful_signal.connect(lambda: self.go_to_login())
        
        self.go_to_welcome()

    def go_to_welcome(self):
        if self.nav_bar:
            self.nav_bar.hide()
        self.stacked_widget.setCurrentWidget(self.welcome_page)

    def go_to_login(self):
        if self.nav_bar:
            self.nav_bar.hide()
        self.stacked_widget.setCurrentWidget(self.login_page)

    def go_to_signup(self):
        if self.nav_bar:
            self.nav_bar.hide()
        self.stacked_widget.setCurrentWidget(self.signup_page)

    def go_to_home(self, user_id):
        self.user_id = user_id
        user_data = self.db_manager.get_user_by_id(user_id)
        if user_data:
            self.user_email = user_data.get('email', 'User')
            self.is_admin = user_data.get('is_admin', False)

        # Remove old NavBar if it exists
        if self.nav_bar:
            self.main_layout.removeWidget(self.nav_bar)
            self.nav_bar.deleteLater()
            self.nav_bar = None

        # Create new NavBar
        self.nav_bar = NavBar(self, email=self.user_email, is_admin=self.is_admin)
        self.main_layout.insertWidget(0, self.nav_bar)
        
        # Connect NavBar signals
        self.nav_bar.home_clicked.connect(self.go_to_home_page)
        self.nav_bar.viewer_clicked.connect(self.go_to_viewer)
        self.nav_bar.saved_models_clicked.connect(self.go_to_saved_models)
        self.nav_bar.admin_clicked.connect(self.go_to_admin_page)
        
        self.nav_bar.profile_menu.aboutToShow.connect(self.update_profile_menu)
        self.nav_bar.logout_action.triggered.connect(self.logout)
        # CONNECTING THE NEW ACTION HERE
        self.nav_bar.account_action.triggered.connect(self.go_to_my_account) 

        # Initialize pages if they don't exist
        if not self.home_page:
            self.home_page = HomePage(self)
            self.stacked_widget.addWidget(self.home_page)
            self.home_page.viewer_clicked.connect(self.go_to_viewer)
            self.home_page.saved_models_clicked.connect(self.go_to_saved_models)

        if not self.viewer_page:
            self.viewer_page = GLBViewerApp(self, db_manager=self.db_manager, user_id=self.user_id)
            self.stacked_widget.addWidget(self.viewer_page)

        if not self.saved_models_page:
            # Note: SavedModelsPage must be imported from saved_models_page.saved_models_logic
            self.saved_models_page = SavedModelsPage(self, db_manager=self.db_manager, user_id=self.user_id)
            self.stacked_widget.addWidget(self.saved_models_page)
            
        if self.is_admin and not self.admin_page:
            self.admin_page = AdminPage(self, db_manager=self.db_manager)
            self.stacked_widget.addWidget(self.admin_page)
            
        # INITIALIZING THE NEW PAGE
        if not self.my_account_page:
            self.my_account_page = MyAccountPage(self, db_manager=self.db_manager, user_id=self.user_id)
            self.stacked_widget.addWidget(self.my_account_page)

        self.nav_bar.show()
        self.stacked_widget.setCurrentWidget(self.home_page)

    def go_to_home_page(self):
        self.stacked_widget.setCurrentWidget(self.home_page)

    def go_to_viewer(self):
        if self.viewer_page:
            self.viewer_page.user_id = self.user_id
        self.stacked_widget.setCurrentWidget(self.viewer_page)

    def go_to_saved_models(self):
        # FIX: Call the correct method defined in your saved_models_logic.py
        if self.saved_models_page:
            self.saved_models_page.user_id = self.user_id
            self.saved_models_page.populate_model_list() # <--- CORRECTED METHOD CALL
        self.stacked_widget.setCurrentWidget(self.saved_models_page)
    
    def go_to_admin_page(self):
        if self.is_admin and self.admin_page:
            self.stacked_widget.setCurrentWidget(self.admin_page)

    # NEW NAVIGATION METHOD
    def go_to_my_account(self):
        """Navigates to the My Account page and updates user data."""
        if self.my_account_page:
            # Refresh user data before showing the page
            self.my_account_page.update_user_id(self.user_id) 
        self.stacked_widget.setCurrentWidget(self.my_account_page)

    def update_profile_menu(self):
        self.nav_bar.profile_button.setText(self.user_email)

    def load_and_show_model(self, glb_path):
        QMessageBox.information(
            self,
            "Model Ready!",
            "The 3D model has been successfully created. Displaying now!"
        )
        self.go_to_viewer()
        if self.viewer_page:
            self.viewer_page.load_model_from_file(glb_path)

    def logout(self):
        self.user_id = None
        self.user_email = "User"
        self.is_admin = False
        if self.nav_bar:
            self.nav_bar.hide()
        self.go_to_login()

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
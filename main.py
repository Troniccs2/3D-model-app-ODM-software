import sys
import os
import bcrypt

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QStackedWidget, QMessageBox,
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QMenu, QAction
)
from PyQt5.QtCore import Qt, QCoreApplication, pyqtSignal
from PyQt5.QtGui import QPixmap, QCursor

# === background helpers ===
from bg_helper import apply_background, apply_background_blur, GLASS_PANEL_QSS  # <-- import tokens


from db_manager import DBManager
from pages import WelcomePage, LoginPage, SignupPage
from home_page.home import HomePage
from viewer_page.viewer_logic import GLBViewerApp
from saved_models_page.saved_models_logic import SavedModelsPage
from admin_page.admin_logic import AdminPage
from account_page.account import MyAccountPage

# path for imports (Necessary if running from a parent directory)
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


class NavBar(QWidget):
    home_clicked = pyqtSignal()
    viewer_clicked = pyqtSignal()
    saved_models_clicked = pyqtSignal()
    admin_clicked = pyqtSignal()

    def __init__(self, parent=None, user_name=None, email="user@example.com", is_admin=False):
        super().__init__(parent)
        self.user_name = user_name
        self.email = email
        self.is_admin = is_admin
        self.setFixedHeight(50)
        self.setAttribute(Qt.WA_StyledBackground, True)

        # Transparent bar so the global background shows through
        self.setStyleSheet("""
            QWidget {
                background: transparent;
                color: #EAEAEA;
                font-family: 'Segoe UI', 'Arial', sans-serif;
            }
            QPushButton {
                background-color: rgba(0, 0, 0, 0.35);
                color: #EAEAEA;
                border: 1px solid rgba(255,255,255,0.20);
                border-radius: 8px;
                padding: 6px 14px;
                font-size: 10pt;
                font-weight: 500;
                min-height: 25px;
            }
            QPushButton:hover {
                background-color: rgba(0, 0, 0, 0.55);
                border: 1px solid rgba(255,255,255,0.40);
            }
            QPushButton#AdminButton {
                background-color: #F6C445;
                border: none;
                color: #111;
                font-weight: 700;
            }
            QLabel#ProfileAvatar {
                width: 40px;
                height: 40px;
                border: 2px solid #16A3A0;
                border-radius: 6px;
                background-color: rgba(0,0,0,0.45);
                color: white;
                font-size: 16pt;
                font-weight: bold;
                qproperty-alignment: AlignCenter;
            }
            QLabel#ProfileAvatar:hover { border-color: #FFFFFF; }
            QLabel#UserNameLabel { min-width:0; max-width:0; padding:0; margin:0; color: transparent; }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 0, 15, 0)
        layout.setSpacing(10)

        # Navigation Buttons
        btn_home = QPushButton("Home")
        btn_viewer = QPushButton("Viewer")
        btn_saved = QPushButton("  SavedModels")
        for b in (btn_home, btn_viewer, btn_saved):
            b.setFixedWidth(120)
        btn_home.clicked.connect(self.home_clicked.emit)
        btn_viewer.clicked.connect(self.viewer_clicked.emit)
        btn_saved.clicked.connect(self.saved_models_clicked.emit)

        layout.addWidget(btn_home)
        layout.addWidget(btn_viewer)
        layout.addWidget(btn_saved)

        if self.is_admin:
            btn_admin = QPushButton("Admin")
            btn_admin.setObjectName("AdminButton")
            btn_admin.setFixedWidth(120)
            btn_admin.clicked.connect(self.admin_clicked.emit)
            layout.addWidget(btn_admin)

        layout.addStretch()

        # Profile avatar and name (name hidden, avatar clickable)
        self.profile_name_label = QLabel(self.user_name if self.user_name else "")
        self.profile_name_label.setObjectName("UserNameLabel")
        self.profile_name_label.hide()

        self.profile_avatar_label = QLabel(self)
        self.profile_avatar_label.setObjectName("ProfileAvatar")
        self.profile_avatar_label.setFixedSize(40, 40)

        profile_h_layout = QHBoxLayout()
        profile_h_layout.setContentsMargins(0, 0, 0, 0)
        profile_h_layout.addWidget(self.profile_name_label)
        profile_h_layout.addWidget(self.profile_avatar_label)
        layout.addLayout(profile_h_layout)

        # Menu
        self.profile_menu = QMenu(self)
        self.account_action = QAction("My Account", self)
        self.logout_action = QAction("Logout", self)
        self.profile_menu.addAction(self.account_action)
        self.profile_menu.addAction(self.logout_action)
        self.profile_avatar_label.mousePressEvent = self.show_profile_menu
        self.update_avatar_display(self.user_name, image_path=None)

    def _apply_square_image_navbar(self, label, path, size):
        pixmap = QPixmap(path).scaled(size, size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        if pixmap.isNull():
            return
        x = (pixmap.width() - size) // 2
        y = (pixmap.height() - size) // 2
        pixmap = pixmap.copy(x, y, size, size)
        label.setPixmap(pixmap)

    def update_avatar_display(self, user_name, image_path=None):
        self.user_name = user_name
        size = 40
        if self.user_name and self.user_name.strip():
            first_letter = self.user_name[0].upper()
        else:
            first_letter = self.email[0].upper() if self.email and '@' in self.email else '?'
        if image_path and os.path.exists(image_path):
            self.profile_avatar_label.setText("")
            self._apply_square_image_navbar(self.profile_avatar_label, image_path, size)
        else:
            self.profile_avatar_label.setText(first_letter)
            self.profile_avatar_label.setPixmap(QPixmap())

    def show_profile_menu(self, event):
        if event.button() == Qt.LeftButton:
            self.profile_menu.exec_(QCursor.pos())


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("accidentsScene3DModeler")
        self.setGeometry(100, 100, 1000, 800)
        self.setAttribute(Qt.WA_StyledBackground, True)

        # default: sharp (welcome/login/signup)
        self.set_global_background("sharp")

        self.user_id = None
        self.user_email = "User"
        self.user_name_display = None
        self.is_admin = False

        self.main_layout = QVBoxLayout()
        self.central_widget = QWidget()
        self.central_widget.setLayout(self.main_layout)
        self.central_widget.setAttribute(Qt.WA_StyledBackground, True)
        self.central_widget.setStyleSheet("background: transparent;")
        self.setCentralWidget(self.central_widget)

        self.nav_bar = None

        self.stacked_widget = QStackedWidget()
        self.main_layout.addWidget(self.stacked_widget)

        # NEW: make stacked widget itself transparent so it never paints white
        self._force_transparent(self.stacked_widget)

        try:
            self.db_manager = DBManager()
        except Exception as e:
            QMessageBox.critical(self, "Database Connection Error",
                                 f"Failed to connect to the database.\n\nError: {e}")
            sys.exit(1)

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
        self.my_account_page = None

        self.stacked_widget.addWidget(self.welcome_page)
        self.stacked_widget.addWidget(self.login_page)
        self.stacked_widget.addWidget(self.signup_page)

        self.welcome_page.goto_login_signal.connect(self.go_to_login)
        self.welcome_page.goto_signup_signal.connect(self.go_to_signup)
        self.login_page.goto_signup_signal.connect(self.go_to_signup)
        self.login_page.goto_home_signal.connect(self.go_to_home)
        self.signup_page.goto_login_signal.connect(self.go_to_login)  # enable "Log in" on signup page
        self.signup_page.signup_successful_signal.connect(lambda: self.go_to_login())

        self.go_to_welcome()

    # === Utility: ensure a widget paints transparent over the global background ===
    def _force_transparent(self, w: QWidget):
        if not w:
            return
        w.setAttribute(Qt.WA_StyledBackground, True)
        try:
            w.setAutoFillBackground(False)
        except Exception:
            pass
        w.setStyleSheet((w.styleSheet() + " background: transparent; ").strip())

    # === GLOBAL BACKGROUND SWITCH ===
    def set_global_background(self, mode="sharp"):
        """Apply the background image to the entire window (navbar + pages)."""
        self.setStyleSheet("")
        if mode == "blur":
            apply_background_blur(self, radius=20)
        else:
            apply_background(self)

        if self.centralWidget():
            self._force_transparent(self.centralWidget())
        if hasattr(self, "nav_bar") and self.nav_bar:
            self._force_transparent(self.nav_bar)

    # --- NAVIGATION LOGIC ---
    def go_to_welcome(self):
        if self.nav_bar:
            self.nav_bar.hide()
        self.set_global_background("sharp")
        self.stacked_widget.setCurrentWidget(self.welcome_page)

    def go_to_login(self):
        if self.nav_bar:
            self.nav_bar.hide()
        self.set_global_background("sharp")
        self.stacked_widget.setCurrentWidget(self.login_page)

    def go_to_signup(self):
        if self.nav_bar:
            self.nav_bar.hide()
        self.set_global_background("sharp")
        self.stacked_widget.setCurrentWidget(self.signup_page)

    def go_to_home(self, user_id):
        self.user_id = user_id
        user_data = self.db_manager.get_user_by_id(user_id)

        if user_data:
            self.user_email = user_data.get('email', 'User')
            self.is_admin = user_data.get('is_admin', False)

            name = str(user_data.get('name') or '').strip()
            surname = str(user_data.get('surname') or '').strip()

            if name and surname:
                self.user_name_display = f"{name} {surname}"
            elif name:
                self.user_name_display = name
            elif surname:
                self.user_name_display = surname
            else:
                self.user_name_display = None

        if self.nav_bar:
            self.main_layout.removeWidget(self.nav_bar)
            self.nav_bar.deleteLater()
            self.nav_bar = None

        self.nav_bar = NavBar(
            self,
            user_name=self.user_name_display,
            email=self.user_email,
            is_admin=self.is_admin
        )
        self._force_transparent(self.nav_bar)
        self.main_layout.insertWidget(0, self.nav_bar)

        self.nav_bar.home_clicked.connect(self.go_to_home_page)
        self.nav_bar.viewer_clicked.connect(self.go_to_viewer)
        self.nav_bar.saved_models_clicked.connect(self.go_to_saved_models)
        self.nav_bar.admin_clicked.connect(self.go_to_admin_page)

        self.nav_bar.profile_menu.aboutToShow.connect(self.load_profile_image)
        self.nav_bar.logout_action.triggered.connect(self.logout)
        self.nav_bar.account_action.triggered.connect(self.go_to_my_account)

        if not self.home_page:
            self.home_page = HomePage(self)
            self._force_transparent(self.home_page)
            self.stacked_widget.addWidget(self.home_page)
            self.home_page.viewer_clicked.connect(self.go_to_viewer)
            self.home_page.saved_models_clicked.connect(self.go_to_saved_models)

        if not self.viewer_page:
            self.viewer_page = GLBViewerApp(self, db_manager=self.db_manager, user_id=self.user_id)
            self._force_transparent(self.viewer_page)
            self.stacked_widget.addWidget(self.viewer_page)

        if not self.saved_models_page:
            self.saved_models_page = SavedModelsPage(self, db_manager=self.db_manager, user_id=self.user_id)
            self._force_transparent(self.saved_models_page)
            self.stacked_widget.addWidget(self.saved_models_page)

        if self.is_admin and not self.admin_page:
            self.admin_page = AdminPage(self, db_manager=self.db_manager)
            self._force_transparent(self.admin_page)
            self.stacked_widget.addWidget(self.admin_page)

        if not self.my_account_page:
            self.my_account_page = MyAccountPage(self, db_manager=self.db_manager, user_id=self.user_id)
            self.my_account_page.profile_image_updated.connect(self.update_navbar_avatar)
            self._force_transparent(self.my_account_page)
            self.stacked_widget.addWidget(self.my_account_page)

        self.load_profile_image()
        self.nav_bar.show()
        self.set_global_background()      # logged-in area: blurred background by default
        self.stacked_widget.setCurrentWidget(self.home_page)

    # --- AVATAR HANDLING METHODS ---
    def get_profile_image_path(self):
        return os.path.join("profiles", f"{self.user_id}_avatar.png")

    def load_profile_image(self):
        if self.user_id and self.nav_bar:
            image_path = self.get_profile_image_path()
            self.nav_bar.update_avatar_display(self.user_name_display, image_path)

    def update_navbar_avatar(self, new_image_path):
        if self.nav_bar and self.user_id:
            user_data = self.db_manager.get_user_by_id(self.user_id)
            name = str(user_data.get('name') or '').strip()
            surname = str(user_data.get('surname') or '').strip()
            self.user_email = user_data.get('email', 'User')

            if name and surname:
                self.user_name_display = f"{name} {surname}"
            elif name:
                self.user_name_display = name
            elif surname:
                self.user_name_display = surname
            else:
                self.user_name_display = None

            self.nav_bar.update_avatar_display(self.user_name_display, new_image_path)

    # --- NAVIGATION (keep blur across logged-in pages) ---
    def go_to_home_page(self):
        self.set_global_background()
        self.stacked_widget.setCurrentWidget(self.home_page)

    def go_to_viewer(self):
        self.set_global_background()
        if self.viewer_page:
            self.viewer_page.user_id = self.user_id
        self.stacked_widget.setCurrentWidget(self.viewer_page)

    def go_to_saved_models(self):
        self.set_global_background()
        if self.saved_models_page:
            self.saved_models_page.user_id = self.user_id
            self.saved_models_page.populate_model_list()
        self.stacked_widget.setCurrentWidget(self.saved_models_page)

    def go_to_admin_page(self):
        self.set_global_background()
        if self.is_admin and self.admin_page:
            self.stacked_widget.setCurrentWidget(self.admin_page)

    def go_to_my_account(self):
        self.set_global_background("blur")
        if self.my_account_page:
            self.my_account_page.update_user_id(self.user_id)
            self.stacked_widget.setCurrentWidget(self.my_account_page)

    def load_and_show_model(self, glb_path):
        QMessageBox.information(self, "Model Ready!", "The 3D model has been successfully created. Displaying now!")
        self.go_to_viewer()
        if self.viewer_page:
            self.viewer_page.load_model_from_file(glb_path)

    
    def logout(self):
        msg = QMessageBox(self)
        msg.setWindowTitle("Logout Confirmation")
        msg.setText("Are you sure you want to log out?")
        msg.setIcon(QMessageBox.Question)
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)

        # Grab the created buttons and style them directly (reliable across platforms)
        yes_btn = msg.button(QMessageBox.Yes)
        no_btn = msg.button(QMessageBox.No)
        yes_btn.setStyleSheet("color: white;")
        no_btn.setStyleSheet("color: white;")

        reply = msg.exec_()
        if reply == QMessageBox.Yes:
            self.user_id = None
            self.user_email = "User"
            self.user_name_display = None
            self.is_admin = False
            if self.nav_bar:
                self.nav_bar.hide()
            self.set_global_background("sharp")
            self.go_to_login()

    def closeEvent(self, event):
        if hasattr(self, "db_manager") and self.db_manager:
            self.db_manager.close()
        event.accept()


if __name__ == '__main__':
    QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    app = QApplication(sys.argv)

    # Install global glass tokens so `.glass` panels and `.primary` buttons look consistent
    app.setStyleSheet(app.styleSheet() + GLASS_PANEL_QSS)

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())





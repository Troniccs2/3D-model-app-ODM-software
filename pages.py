import os
import re
import bcrypt
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QCheckBox, QMessageBox
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QTimer, pyqtSignal

# Background helpers
from bg_helper import apply_background, apply_background_blur


class WelcomePage(QWidget):
    goto_login_signal = pyqtSignal()
    goto_signup_signal = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        # Sharp background for landing page
        try:
            apply_background(self)   
        except Exception:
            pass

        # Subtle full-window scrim for readability
        self._scrim = QWidget(self)
        self._scrim.setStyleSheet("background-color: rgba(0, 0, 0, 0.28);")
        self._scrim.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self._scrim.lower()
        self._update_scrim_geometry()

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        # Helpers: make transparent & add shadow
        def make_transparent(w):
            w.setStyleSheet((w.styleSheet() + " background: transparent; ").strip())

        def add_shadow(w, radius=12, y_offset=2):
            from PyQt5.QtWidgets import QGraphicsDropShadowEffect
            shadow = QGraphicsDropShadowEffect(self)
            shadow.setBlurRadius(radius)
            shadow.setOffset(0, y_offset)
            shadow.setColor(Qt.black)
            w.setGraphicsEffect(shadow)

        title_label = QLabel("Revolutionize Accident Reconstruction.")
        title_label.setFont(QFont("Arial", 48, QFont.Bold))
        title_label.setStyleSheet("color: white;")
        make_transparent(title_label)
        add_shadow(title_label, radius=18, y_offset=3)
        layout.addWidget(title_label, alignment=Qt.AlignCenter)

        subtitle_label = QLabel("Visualize, Analyze, Accelerate.")
        subtitle_label.setFont(QFont("Arial", 32, QFont.Bold))
        subtitle_label.setStyleSheet("color: rgb(70, 170, 255);")
        make_transparent(subtitle_label)
        add_shadow(subtitle_label, radius=14, y_offset=2)
        layout.addWidget(subtitle_label, alignment=Qt.AlignCenter)

        description_text = (
            "accidentsScene3DModeler transforms complex accident data into interactive 3D models.\n"
            "Gain unparalleled insights, enhance collaboration, and streamline reporting\n"
            "for law enforcement and insurance professionals. Engineered for precision\n"
            "and efficiency, it empowers you to recreate scenes with forensic accuracy,\n"
            "fostering clarity and informed decision-making."
        )
        description_label = QLabel(description_text)
        description_label.setFont(QFont("Arial", 20))
        description_label.setStyleSheet("color: rgb(200, 220, 255);")
        description_label.setAlignment(Qt.AlignCenter)
        make_transparent(description_label)
        layout.addWidget(description_label)

        button_layout = QHBoxLayout()
        button_layout.setAlignment(Qt.AlignCenter)

        login_button = QPushButton("Log In")
        signup_button = QPushButton("Sign Up")

        login_button.setFixedSize(200, 50)
        signup_button.setFixedSize(200, 50)

        # High-contrast buttons with glow
        button_style = """
        QPushButton {
            background-color: #0078D7;
            color: white;
            font-weight: bold;
            border-radius: 8px;
            border: 2px solid rgba(255, 255, 255, 0.65);
            padding: 10px 14px;
        }
        QPushButton:hover {
            background-color: #1E90FF;
            border: 2px solid #FFFFFF;
        }
        QPushButton:pressed {
            background-color: #005A9E;
        }
        """
        login_button.setStyleSheet(button_style)
        signup_button.setStyleSheet(button_style)

        from PyQt5.QtWidgets import QGraphicsDropShadowEffect
        def add_button_glow(btn):
            glow = QGraphicsDropShadowEffect(self)
            glow.setBlurRadius(24)
            glow.setColor(Qt.white)
            glow.setOffset(0, 0)
            btn.setGraphicsEffect(glow)

        add_button_glow(login_button)
        add_button_glow(signup_button)

        make_transparent(login_button)
        make_transparent(signup_button)

        login_button.clicked.connect(self.goto_login_signal.emit)
        signup_button.clicked.connect(self.goto_signup_signal.emit)

        button_layout.addWidget(login_button)
        button_layout.addWidget(signup_button)
        layout.addLayout(button_layout)

        layout.addStretch()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_scrim_geometry()

    def _update_scrim_geometry(self):
        if hasattr(self, "_scrim") and self._scrim:
            self._scrim.setGeometry(self.rect())


class LoginPage(QWidget):
    goto_signup_signal = pyqtSignal()
    goto_home_signal = pyqtSignal(int)

    def __init__(self, parent=None, db_manager=None):
        super().__init__(parent)
        self.db_manager = db_manager

        # Blurred background for non-landing pages
        try:
            apply_background_blur(self, radius=20)
        except Exception:
            pass

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        # Remove solid fill so blur shows; keep text readable
        self.setStyleSheet("color: white;")

        title_label = QLabel("Welcome Back!")
        title_label.setFont(QFont("Arial", 48, QFont.Bold))
        title_label.setStyleSheet("color: white; background: transparent;")
        layout.addWidget(title_label, alignment=Qt.AlignCenter)

        subtitle_label = QLabel("Sign in to access your account.")
        subtitle_label.setFont(QFont("Arial", 20))
        subtitle_label.setStyleSheet("color: rgb(200, 220, 255); background: transparent;")
        layout.addWidget(subtitle_label, alignment=Qt.AlignCenter)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("john.doe@example.com")
        self.email_input.setFixedSize(400, 40)
        self.email_input.setStyleSheet("background-color: rgba(240, 240, 240, 0.92); color: rgb(40, 40, 40); border-radius: 5px; padding: 5px;")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedSize(400, 40)
        self.password_input.setStyleSheet("background-color: rgba(240, 240, 240, 0.92); color: rgb(40, 40, 40); border-radius: 5px; padding: 5px;")

        layout.addWidget(QLabel("Email Address"), alignment=Qt.AlignCenter)
        layout.addWidget(self.email_input, alignment=Qt.AlignCenter)
        layout.addSpacing(10)
        layout.addWidget(QLabel("Password"), alignment=Qt.AlignCenter)
        layout.addWidget(self.password_input, alignment=Qt.AlignCenter)

        login_button = QPushButton("Login")
        login_button.setFixedSize(400, 50)
        login_button.setStyleSheet("background-color: rgb(0, 120, 215); color: white; border-radius: 8px;")

        google_button = QPushButton("Sign in with Google")
        google_button.setFixedSize(400, 50)
        google_button.setStyleSheet("background-color: rgb(220, 80, 60); color: white; border-radius: 8px;")

        layout.addSpacing(20)
        layout.addWidget(login_button, alignment=Qt.AlignCenter)
        layout.addWidget(google_button, alignment=Qt.AlignCenter)

        login_button.clicked.connect(self.handle_login)
        google_button.clicked.connect(lambda: print("Google sign-in clicked"))

        forgot_password_link = QPushButton("Forgot password?")
        forgot_password_link.setFlat(True)
        forgot_password_link.setStyleSheet("color: rgb(100, 180, 255); background: transparent;")
        forgot_password_link.clicked.connect(lambda: print("Forgot password clicked"))

        signup_link_label = QLabel("Don't have an account?")
        signup_link_label.setStyleSheet("color: rgb(200, 220, 255); background: transparent;")
        signup_link_button = QPushButton("Sign up")
        signup_link_button.setFlat(True)
        signup_link_button.setStyleSheet("color: rgb(100, 180, 255); background: transparent;")
        signup_link_button.clicked.connect(self.goto_signup_signal.emit)

        layout.addWidget(forgot_password_link, alignment=Qt.AlignCenter)

        link_layout = QHBoxLayout()
        link_layout.addStretch()
        link_layout.addWidget(signup_link_label)
        link_layout.addWidget(signup_link_button)
        link_layout.addStretch()
        layout.addLayout(link_layout)

        layout.addStretch()

    def handle_login(self):
        email = self.email_input.text()
        password = self.password_input.text()

        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            QMessageBox.warning(self, "Login Error", "Please enter a valid email address.")
            return

        if not self.db_manager:
            QMessageBox.critical(self, "Database Error", "Database connection is not available.")
            return

        user_data = self.db_manager.get_user(email)

        if user_data and bcrypt.checkpw(password.encode('utf-8'), user_data['password_hash'].encode('utf-8')):
            QMessageBox.information(self, "Login Successful", "Login successful! Redirecting...")
            QTimer.singleShot(1500, lambda: self.goto_home_signal.emit(user_data['id']))
        else:
            QMessageBox.warning(self, "Login Error", "Invalid email or password.")

    def clear_fields(self):
        self.email_input.setText("")
        self.password_input.setText("")

    def goto_signup(self):
        self.goto_signup_signal.emit()


class SignupPage(QWidget):
    goto_login_signal = pyqtSignal()
    signup_successful_signal = pyqtSignal(int)

    def __init__(self, parent=None, db_manager=None):
        super().__init__(parent)
        self.db_manager = db_manager

        # Blurred background here as well
        try:
            apply_background_blur(self, radius=20)
        except Exception:
            pass

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        # Remove solid fill; keep text white
        self.setStyleSheet("color: white;")

        title_label = QLabel("Create Account")
        title_label.setFont(QFont("Arial", 48, QFont.Bold))
        title_label.setStyleSheet("color: white; background: transparent;")
        layout.addWidget(title_label, alignment=Qt.AlignCenter)

        subtitle_label = QLabel("Sign up to get started with accidentsScene3DModeler")
        subtitle_label.setFont(QFont("Arial", 20))
        subtitle_label.setStyleSheet("color: rgb(200, 220, 255); background: transparent;")
        layout.addWidget(subtitle_label, alignment=Qt.AlignCenter)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Full Name")
        self.name_input.setFixedSize(400, 40)
        self.name_input.setStyleSheet("background-color: rgba(240, 240, 240, 0.92); color: rgb(40, 40, 40); border-radius: 5px; padding: 5px;")

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email Address")
        self.email_input.setFixedSize(400, 40)
        self.email_input.setStyleSheet("background-color: rgba(240, 240, 240, 0.92); color: rgb(40, 40, 40); border-radius: 5px; padding: 5px;")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Create Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedSize(400, 40)
        self.password_input.setStyleSheet("background-color: rgba(240, 240, 240, 0.92); color: rgb(40, 40, 40); border-radius: 5px; padding: 5px;")

        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Confirm Password")
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input.setFixedSize(400, 40)
        self.confirm_password_input.setStyleSheet("background-color: rgba(240, 240, 240, 0.92); color: rgb(40, 40, 40); border-radius: 5px; padding: 5px;")

        layout.addWidget(QLabel("Full Name"), alignment=Qt.AlignCenter)
        layout.addWidget(self.name_input, alignment=Qt.AlignCenter)
        layout.addSpacing(10)
        layout.addWidget(QLabel("Email Address"), alignment=Qt.AlignCenter)
        layout.addWidget(self.email_input, alignment=Qt.AlignCenter)
        layout.addSpacing(10)
        layout.addWidget(QLabel("Password"), alignment=Qt.AlignCenter)
        layout.addWidget(self.password_input, alignment=Qt.AlignCenter)
        layout.addSpacing(10)
        layout.addWidget(QLabel("Confirm Password"), alignment=Qt.AlignCenter)
        layout.addWidget(self.confirm_password_input, alignment=Qt.AlignCenter)

        terms_layout = QHBoxLayout()
        self.terms_checkbox = QCheckBox()
        self.terms_checkbox.setStyleSheet("color: rgb(200, 220, 255); background: transparent;")
        terms_label = QLabel("I agree to the Terms of Service and Privacy Policy")
        terms_label.setStyleSheet("color: rgb(200, 220, 255); background: transparent;")
        terms_layout.addStretch()
        terms_layout.addWidget(self.terms_checkbox)
        terms_layout.addWidget(terms_label)
        terms_layout.addStretch()
        layout.addLayout(terms_layout)

        signup_button = QPushButton("Create Account")
        signup_button.setFixedSize(400, 50)
        signup_button.setStyleSheet("background-color: rgb(0, 120, 215); color: white; border-radius: 8px;")

        google_button = QPushButton("Sign up with Google")
        google_button.setFixedSize(400, 50)
        google_button.setStyleSheet("background-color: rgb(220, 80, 60); color: white; border-radius: 8px;")

        layout.addSpacing(20)
        layout.addWidget(signup_button, alignment=Qt.AlignCenter)
        layout.addWidget(google_button, alignment=Qt.AlignCenter)

        signup_button.clicked.connect(self.handle_signup)
        google_button.clicked.connect(lambda: print("Google sign-up clicked"))

        login_link_label = QLabel("Already have an account?")
        login_link_label.setStyleSheet("color: rgb(200, 220, 255); background: transparent;")
        login_link_button = QPushButton("Log in")
        login_link_button.setFlat(True)
        login_link_button.setStyleSheet("color: rgb(100, 180, 255); background: transparent;")
        login_link_button.clicked.connect(self.goto_login_signal.emit)

        link_layout = QHBoxLayout()
        link_layout.addStretch()
        link_layout.addWidget(login_link_label)
        link_layout.addWidget(login_link_button)
        link_layout.addStretch()
        layout.addLayout(link_layout)

        layout.addStretch()

    def handle_signup(self):
        name = self.name_input.text()
        email = self.email_input.text()
        password = self.password_input.text()
        confirm_password = self.confirm_password_input.text()

        if not name or not email or not password or not confirm_password:
            QMessageBox.warning(self, "Signup Error", "Please fill in all fields.")
            return

        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            QMessageBox.warning(self, "Signup Error", "Please enter a valid email address.")
            return

        if len(password) < 8 or not re.search(r'\d', password) or not re.search(r'[A-Z]', password):
            QMessageBox.warning(self, "Signup Error", "Password must be at least 8 characters long and contain at least one number and one uppercase letter.")
            return

        if password != confirm_password:
            QMessageBox.warning(self, "Signup Error", "Passwords do not match.")
            return

        if not self.terms_checkbox.isChecked():
            QMessageBox.warning(self, "Signup Error", "You must agree to the Terms of Service and Privacy Policy.")
            return

        if not self.db_manager:
            QMessageBox.critical(self, "Database Error", "Database connection is not available.")
            return

        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        insurer_id = 1

        if self.db_manager.create_user(email, hashed_password, insurer_id):
            QMessageBox.information(self, "Signup Successful", "Account created successfully!")

            user_data = self.db_manager.get_user(email)
            if user_data:
                QTimer.singleShot(2000, lambda: self.signup_successful_signal.emit(user_data['id']))
            else:
                QMessageBox.warning(self, "Signup Failed", "User created, but could not retrieve ID.")
        else:
            QMessageBox.warning(self, "Signup Failed", "Could not create account. The email may already be in use.")


    def handle_signup(self):
        name = self.name_input.text()
        email = self.email_input.text()
        password = self.password_input.text()
        confirm_password = self.confirm_password_input.text()

        if not name or not email or not password or not confirm_password:
            QMessageBox.warning(self, "Signup Error", "Please fill in all fields.")
            return

        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            QMessageBox.warning(self, "Signup Error", "Please enter a valid email address.")
            return

        if len(password) < 8 or not re.search(r'\d', password) or not re.search(r'[A-Z]', password):
            QMessageBox.warning(self, "Signup Error", "Password must be at least 8 characters long and contain at least one number and one uppercase letter.")
            return

        if password != confirm_password:
            QMessageBox.warning(self, "Signup Error", "Passwords do not match.")
            return

        if not self.terms_checkbox.isChecked():
            QMessageBox.warning(self, "Signup Error", "You must agree to the Terms of Service and Privacy Policy.")
            return

        if not self.db_manager:
            QMessageBox.critical(self, "Database Error", "Database connection is not available.")
            return

        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        insurer_id = 1

        if self.db_manager.create_user(email, hashed_password, insurer_id):
            QMessageBox.information(self, "Signup Successful", "Account created successfully!")

            user_data = self.db_manager.get_user(email)
            if user_data:
                QTimer.singleShot(2000, lambda: self.signup_successful_signal.emit(user_data['id']))
            else:
                QMessageBox.warning(self, "Signup Failed", "User created, but could not retrieve ID.")
        else:
            QMessageBox.warning(self, "Signup Failed", "Could not create account. The email may already be in use.")


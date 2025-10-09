import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox, QFileDialog, QFrame, QGridLayout, QScrollArea
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QPixmap, QFont

import bcrypt

# Blur helper (full-page blur—window itself is also blurred by MainWindow)
from bg_helper import apply_background_blur

PROFILES_DIR = "profiles"

class MyAccountPage(QWidget):
    profile_image_updated = pyqtSignal(str)

    def __init__(self, parent=None, db_manager=None, user_id=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.user_id = user_id
        self.current_user_data = {}

        # Make the page fully transparent and apply a local blur scrim
        self.setAttribute(Qt.WA_StyledBackground, True)
        try:
            apply_background_blur(self, radius=20)
        except Exception:
            pass

        # Keep text readable; everything else drawn as translucent panels
        self.setStyleSheet((self.styleSheet() + " color: white; background: transparent; ").strip())

        if not os.path.exists(PROFILES_DIR):
            os.makedirs(PROFILES_DIR)

        self.setup_ui()
        self.password_frame.setVisible(False)
        self.new_password_frame.setVisible(False)

    def setup_ui(self):
        self.setStyleSheet(self.styleSheet() + """
            QWidget { background: transparent; font-family: Arial; }
            QLabel { background: transparent; font-size: 10pt; color: #dbe7ff; padding-top: 5px; }
            QLineEdit {
                background-color: rgba(240,240,240,0.92);
                border: 1px solid rgba(255,255,255,0.18);
                border-radius: 12px; padding: 8px; font-size: 10pt; color: #28323a; min-height: 30px;
            }
            QPushButton {
                background-color: #3498db; color: white; border: none; border-radius: 10px;
                padding: 12px 25px; font-size: 14px; font-weight: bold; min-height: 38px;
            }
            QPushButton:hover { background-color: #5dade2; }
            QPushButton:disabled { background-color: #5d6d7e; color: #aeb6bf; }

            QFrame#Container {
                background-color: rgba(0,0,0,0.28);
                border: 1px solid rgba(255,255,255,0.09);
                border-radius: 12px; padding: 0px; max-width: 700px;
            }
            QLabel#AvatarLabel {
                border: 3px solid #3498db; border-radius: 10px;
                background-color: rgba(0,0,0,0.25);
                qproperty-alignment: AlignCenter; font-size: 32pt; font-weight: bold; color: white;
            }
            QLabel#HeaderLabel { font-size: 28pt; font-weight: bold; color: #b5d6ff; margin-bottom: 20px; }
            QLabel#SectionHeader { font-size: 14pt; font-weight: 600; color: #e8f1ff; margin: 20px 0 10px; }
            QFrame#PasswordFrame {
                border: 1px solid rgba(255,255,255,0.09);
                border-radius: 10px; padding: 20px; background-color: rgba(0,0,0,0.22);
            }
            QScrollArea { border: none; background: transparent; }
        """)

        page_layout = QVBoxLayout(self)

        # Transparent scrolling container
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("QScrollArea { background: transparent; }")
        scroll_area.viewport().setStyleSheet("background: transparent;")

        main_content_widget = QWidget()
        main_content_layout = QVBoxLayout(main_content_widget)
        main_content_layout.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
        main_content_layout.setContentsMargins(40, 40, 40, 40)

        container_frame = QFrame()
        container_frame.setObjectName("Container")
        container_frame.setFixedWidth(700)

        content_layout = QVBoxLayout(container_frame)
        content_layout.setAlignment(Qt.AlignTop)
        content_layout.setSpacing(20)

        # Header
        header_layout = QHBoxLayout()
        header_layout.addStretch()
        header_label = QLabel("My Account Settings")
        header_label.setObjectName("HeaderLabel")
        header_label.setFont(QFont("Arial", 28, QFont.Bold))
        header_layout.addWidget(header_label)
        header_layout.addStretch()
        content_layout.addLayout(header_layout)

        # Avatar section
        avatar_section_layout = QHBoxLayout()
        avatar_section_layout.setAlignment(Qt.AlignLeft)

        self.avatar_label = QLabel("?")
        self.avatar_label.setObjectName("AvatarLabel")
        avatar_size = 100
        self.avatar_label.setFixedSize(avatar_size, avatar_size)

        avatar_section_layout.addWidget(self.avatar_label)
        avatar_section_layout.addSpacing(25)

        avatar_buttons = QVBoxLayout()
        self.btn_upload_avatar = self._create_btn("Upload New Avatar", self.upload_avatar)
        avatar_buttons.addWidget(self.btn_upload_avatar)
        avatar_buttons.addStretch(1)
        avatar_section_layout.addLayout(avatar_buttons)
        avatar_section_layout.addStretch(1)
        content_layout.addLayout(avatar_section_layout)
        content_layout.addSpacing(40)

        # Personal info
        info_header = QLabel("Personal Information")
        info_header.setObjectName("SectionHeader")
        content_layout.addWidget(info_header)

        grid = QGridLayout()
        grid.setVerticalSpacing(15)
        grid.setHorizontalSpacing(30)

        grid.addWidget(QLabel("Email:"), 0, 0, 1, 2)
        self.email_input = QLineEdit(); self.email_input.setReadOnly(True)
        grid.addWidget(self.email_input, 1, 0, 1, 2)

        grid.addWidget(QLabel("First Name:"), 2, 0)
        self.name_input = QLineEdit()
        grid.addWidget(self.name_input, 3, 0)

        grid.addWidget(QLabel("Surname:"), 2, 1)
        self.surname_input = QLineEdit()
        grid.addWidget(self.surname_input, 3, 1)

        grid.addWidget(QLabel("Insurance Company:"), 4, 0, 1, 2)
        self.insurance_input = QLineEdit()
        grid.addWidget(self.insurance_input, 5, 0, 1, 2)

        content_layout.addLayout(grid)
        content_layout.addSpacing(40)

        # Buttons
        row_buttons = QHBoxLayout()
        row_buttons.setSpacing(20)
        row_buttons.addStretch()
        self.btn_save_info = self._create_btn("Save Personal Changes", self.save_personal_data)
        self.btn_toggle_password = self._create_btn("Change Password", self.toggle_password_section)
        row_buttons.addWidget(self.btn_save_info)
        row_buttons.addWidget(self.btn_toggle_password)
        row_buttons.addStretch()
        content_layout.addLayout(row_buttons)
        content_layout.addSpacing(20)

        # Password section
        self.password_frame = QFrame()
        self.password_frame.setObjectName("PasswordFrame")
        p_layout = QVBoxLayout(self.password_frame)

        self.old_password_frame = QFrame()
        op_layout = QVBoxLayout(self.old_password_frame)
        op_layout.addWidget(QLabel("Current Password:"))
        self.old_password_input = QLineEdit(); self.old_password_input.setEchoMode(QLineEdit.Password)
        self.old_password_input.setStyleSheet("background-color: rgba(240,240,240,0.92); color: #28323a;")
        op_layout.addWidget(self.old_password_input)
        self.btn_verify_password = self._create_btn("Verify Current Password", self.verify_password)
        op_layout.addWidget(self.btn_verify_password)
        p_layout.addWidget(self.old_password_frame)

        self.new_password_frame = QFrame()
        np_layout = QVBoxLayout(self.new_password_frame)
        np_grid = QGridLayout()
        np_grid.setVerticalSpacing(15)
        np_grid.setHorizontalSpacing(25)
        np_grid.addWidget(QLabel("New Password:"), 0, 0)
        self.new_password_input = QLineEdit(); self.new_password_input.setEchoMode(QLineEdit.Password)
        self.new_password_input.setStyleSheet("background-color: rgba(240,240,240,0.92); color: #28323a;")
        np_grid.addWidget(self.new_password_input, 1, 0)
        np_grid.addWidget(QLabel("Confirm New Password:"), 0, 1)
        self.confirm_password_input = QLineEdit(); self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input.setStyleSheet("background-color: rgba(240,240,240,0.92); color: #28323a;")
        np_grid.addWidget(self.confirm_password_input, 1, 1)
        np_layout.addLayout(np_grid)
        self.btn_save_password = self._create_btn("Save New Password", self.save_password_data)
        np_layout.addWidget(self.btn_save_password)
        p_layout.addWidget(self.new_password_frame)

        content_layout.addWidget(self.password_frame)
        content_layout.addStretch(1)

        main_content_layout.addWidget(container_frame)
        scroll_area.setWidget(main_content_widget)
        page_layout.addWidget(scroll_area)

    def _create_btn(self, text, cb):
        b = QPushButton(text); b.clicked.connect(cb)
        b.setStyleSheet("""
            QPushButton {
                background-color: #3498db; color: white; border: none; border-radius: 10px;
                padding: 10px 18px; font-size: 11pt; font-weight: bold;
            }
            QPushButton:hover { background-color: #5dade2; }
        """)
        return b

    # === Handlers (unchanged) ===
    def toggle_password_section(self):
        is_visible = self.password_frame.isVisible()
        self.password_frame.setVisible(not is_visible)
        if not is_visible:
            self.old_password_input.clear()
            self.new_password_input.clear()
            self.confirm_password_input.clear()
            self.new_password_frame.setVisible(False)

    def verify_password(self):
        old_password = self.old_password_input.text().strip()
        if not old_password:
            QMessageBox.warning(self, "Validation Error", "Please enter your current password.")
            return
        hashed_password = self.current_user_data.get('password')
        if not hashed_password or not bcrypt.checkpw(old_password.encode('utf-8'), hashed_password.encode('utf-8')):
            QMessageBox.warning(self, "Validation Error", "Current password is incorrect.")
            self.old_password_input.clear()
            return
        self.new_password_frame.setVisible(True)
        QMessageBox.information(self, "Success", "Current password verified. You can now enter your new password.")
        self.old_password_input.setReadOnly(True)
        self.btn_verify_password.setEnabled(False)

    def save_personal_data(self):
        if self.user_id is None or self.db_manager is None:
            QMessageBox.critical(self, "Error", "User not logged in or DB not available.")
            return
        new_name = self.name_input.text().strip()
        new_surname = self.surname_input.text().strip()
        new_insurance = self.insurance_input.text().strip()
        if (new_name == self.current_user_data.get('name', '') and
            new_surname == self.current_user_data.get('surname', '') and
            new_insurance == self.current_user_data.get('insurance_company', '')):
            QMessageBox.information(self, "Info", "No personal information changes were made to save.")
            return
        self.db_manager.update_user_data(self.user_id, name=new_name, surname=new_surname, insurance_company=new_insurance)
        QMessageBox.information(self, "Success", "Personal information saved successfully.")
        self.load_user_data()
        self.profile_image_updated.emit(self.get_profile_image_path())

    def save_password_data(self):
        if self.user_id is None or self.db_manager is None:
            QMessageBox.critical(self, "Error", "Error.")
            return
        p1 = self.new_password_input.text()
        p2 = self.confirm_password_input.text()
        if not p1 or not p2:
            QMessageBox.warning(self, "Validation Error", "New and confirmation password fields must be filled.")
            return
        if p1 != p2:
            QMessageBox.warning(self, "Validation Error", "New password and confirmation do not match.")
            return
        if len(p1) < 6:
            QMessageBox.warning(self, "Validation Error", "New password must be at least 6 characters long.")
            return
        hashed = bcrypt.hashpw(p1.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        self.db_manager.update_user_data(self.user_id, password=hashed)
        QMessageBox.information(self, "Success", "Password changed successfully.")
        self.old_password_input.clear(); self.new_password_input.clear(); self.confirm_password_input.clear()
        self.password_frame.setVisible(False); self.new_password_frame.setVisible(False)
        self.old_password_input.setReadOnly(False); self.btn_verify_password.setEnabled(True)
        self.load_user_data()

    # Helpers
    def _apply_square_image_from_file(self, label, path, size):
        if not os.path.exists(path): return False
        pixmap = QPixmap(path)
        if pixmap.isNull(): return False
        pixmap = pixmap.scaled(size, size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        x = (pixmap.width() - size) // 2; y = (pixmap.height() - size) // 2
        pixmap = pixmap.copy(x, y, size, size)
        label.setPixmap(pixmap); return True

    def get_profile_image_path(self):
        if self.user_id is None: return None
        return os.path.join(PROFILES_DIR, f"{self.user_id}_avatar.png")

    def load_avatar(self):
        avatar_size = 100
        image_path = self.get_profile_image_path()
        if image_path and os.path.exists(image_path):
            if self._apply_square_image_from_file(self.avatar_label, image_path, avatar_size): return
        user_name = self.current_user_data.get('name') or self.current_user_data.get('email', '?')
        initial = user_name[0].upper()
        self.avatar_label.setText(initial)
        self.avatar_label.setPixmap(QPixmap())

    def update_user_id(self, new_user_id):
        if self.user_id != new_user_id or not self.current_user_data:
            self.user_id = new_user_id
            self.load_user_data()

    def load_user_data(self):
        if self.user_id is None or self.db_manager is None:
            return
        self.current_user_data = self.db_manager.get_user_by_id(self.user_id)
        if self.current_user_data:
            self.email_input.setText(self.current_user_data.get('email', ''))
            self.name_input.setText(self.current_user_data.get('name', ''))
            self.surname_input.setText(self.current_user_data.get('surname', ''))
            self.insurance_input.setText(self.current_user_data.get('insurance_company', ''))
            self.old_password_input.clear(); self.new_password_input.clear(); self.confirm_password_input.clear()
            self.new_password_frame.setVisible(False); self.old_password_input.setReadOnly(False); self.btn_verify_password.setEnabled(True)
            self.load_avatar()
        else:
            QMessageBox.critical(self, "Error", "Could not load user data.")

    def upload_avatar(self):
        if self.user_id is None:
            QMessageBox.warning(self, "Error", "User not logged in.")
            return
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Avatar Image", "", "Image Files (*.png *.jpg *.jpeg)")
        if file_path:
            target_path = self.get_profile_image_path()
            if target_path is None:
                QMessageBox.critical(self, "Error", "Invalid user ID.")
                return
            try:
                original_pixmap = QPixmap(file_path)
                if original_pixmap.isNull():
                    QMessageBox.warning(self, "Upload Error", "Selected file is not a valid image.")
                    return
                avatar_size = 100
                pix = original_pixmap.scaled(avatar_size, avatar_size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
                x = (pix.width() - avatar_size) // 2; y = (pix.height() - avatar_size) // 2
                pix = pix.copy(x, y, avatar_size, avatar_size)
                if not pix.save(target_path, "PNG"):
                    QMessageBox.critical(self, "Save Error", f"Failed to save image to {target_path}.")
                    return
                self._apply_square_image_from_file(self.avatar_label, target_path, avatar_size)
                self.profile_image_updated.emit(target_path)
                QMessageBox.information(self, "Success", "Avatar uploaded and saved.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"An error occurred during image processing: {e}")



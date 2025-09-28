import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, 
    QMessageBox, QFileDialog, QFrame, QGridLayout, QSizePolicy, QScrollArea
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QPixmap, QFont

import bcrypt

# Define the relative path to the profiles directory
PROFILES_DIR = "profiles"

class MyAccountPage(QWidget):
    """
    Page for users to view and update their profile information and avatar.
    The styling is updated for a seamless dark background and clean hierarchy.
    """
    profile_image_updated = pyqtSignal(str) 

    def __init__(self, parent=None, db_manager=None, user_id=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.user_id = user_id
        self.current_user_data = {}
        
        if not os.path.exists(PROFILES_DIR):
            os.makedirs(PROFILES_DIR)
            
        self.setup_ui()
        # Initialize password section visibility as hidden
        self.password_frame.setVisible(False) 
        # New: Hide the new password fields initially
        self.new_password_frame.setVisible(False)

    def setup_ui(self):
        """Sets up the layout and widgets for the account page with the seamless dark theme."""
        
        # --- GLBViewerApp Seamless Dark Theme Styles ---
        self.setStyleSheet("""
            QWidget {
                background-color: #2c3e50; /* Primary Background (Dark Blue/Gray) */
                color: #ecf0f1; /* Light text */
                font-family: Arial;
            }
            
            QLabel {
                /* CRITICAL FIX: Make QLabel background transparent to prevent light blocks */
                background-color: transparent; 
                font-size: 10pt;
                color: #bdc3c7; /* Subdued label color */
                padding-top: 5px;
            }
            
            QLineEdit {
                /* Input field background (Slightly darker than main background for contrast) */
                background-color: #34495e; 
                border: 1px solid #5d6d7e; 
                border-radius: 15px;
                padding: 8px; 
                font-size: 10pt;
                color: #ecf0f1;
                min-height: 30px; 
            }
            
            QPushButton {
                background-color: #3498db; /* Accent color (Ocean Blue) */
                color: white; 
                border: none;
                border-radius: 8px; 
                padding: 12px 25px; 
                font-size: 14px; 
                font-weight: bold;
                min-height: 38px; 
            }
            
            QPushButton:hover {
                background-color: #5dade2;
            }

            QPushButton:disabled {
                background-color: #5d6d7e;
                color: #aeb6bf;
            }

            QFrame#Container {
                /* CRITICAL FIX: Match primary background to remove the inner box */
                background-color: #2c3e50; 
                border: none; 
                border-radius: 0px; 
                padding: 0px; 
                max-width: 700px; 
            }
            
            QLabel#AvatarLabel {
                border: 3px solid #3498db; 
                border-radius: 10px; 
                /* Avatar background (Use slightly lighter color for visibility against the dark background) */
                background-color: #34495e; 
                qproperty-alignment: AlignCenter;
                font-size: 32pt;
                font-weight: bold;
                color: white;
            }
            
            QLabel#HeaderLabel {
                background-color: transparent; /* Ensure header label is transparent */
                font-size: 28pt; 
                font-weight: bold;
                color: #3498db; 
                margin-bottom: 20px;
            }
            
            QLabel#SectionHeader {
                background-color: transparent; /* Ensure section header is transparent */
                font-size: 14pt;
                font-weight: 600;
                color: #ecf0f1;
                margin-top: 20px;
                margin-bottom: 10px;
            }
            
            QFrame#PasswordFrame { 
                border: 1px solid #5d6d7e;
                border-radius: 5px;
                padding: 20px;
                background-color: #2c3e50; 
            }
            
            QScrollArea {
                border: none;
                background-color: #2c3e50;
            }
            QScrollBar:vertical {
                border: none;
                background: #1a2a3a;
                width: 10px;
            }
            QScrollBar::handle:vertical {
                background: #3498db;
                min-height: 20px;
                border-radius: 5px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)

        page_layout = QVBoxLayout(self)
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        main_content_widget = QWidget()
        main_content_layout = QVBoxLayout(main_content_widget)
        main_content_layout.setAlignment(Qt.AlignTop | Qt.AlignHCenter) # Corrected here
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

        # --- AVATAR SECTION ---
        avatar_section_layout = QHBoxLayout()
        avatar_section_layout.setAlignment(Qt.AlignLeft)
        
        self.avatar_label = QLabel("?")
        self.avatar_label.setObjectName("AvatarLabel")
        avatar_size = 100
        self.avatar_label.setFixedSize(avatar_size, avatar_size)
        
        avatar_section_layout.addWidget(self.avatar_label)
        avatar_section_layout.addSpacing(25)
        
        # Avatar Buttons
        avatar_button_layout = QVBoxLayout()
        self.btn_upload_avatar = self._create_styled_sub_button("Upload New Avatar", self.upload_avatar)
        
        avatar_button_layout.addWidget(self.btn_upload_avatar)
        avatar_button_layout.addStretch(1)
        
        avatar_section_layout.addLayout(avatar_button_layout)
        avatar_section_layout.addStretch(1)
        
        content_layout.addLayout(avatar_section_layout)
        content_layout.addSpacing(40)
        
        # --- PERSONAL INFO SECTION (2-Column Side-by-Side Grid) ---
        
        info_header = QLabel("Personal Information")
        info_header.setObjectName("SectionHeader")
        content_layout.addWidget(info_header)
        
        info_grid = QGridLayout()
        info_grid.setVerticalSpacing(15)
        info_grid.setHorizontalSpacing(30)
        
        info_grid.addWidget(QLabel("Email:"), 0, 0, 1, 2)
        self.email_input = QLineEdit()
        self.email_input.setReadOnly(True)
        info_grid.addWidget(self.email_input, 1, 0, 1, 2)
        
        info_grid.addWidget(QLabel("First Name:"), 2, 0)
        self.name_input = QLineEdit()
        info_grid.addWidget(self.name_input, 3, 0)
        
        info_grid.addWidget(QLabel("Surname:"), 2, 1)
        self.surname_input = QLineEdit()
        info_grid.addWidget(self.surname_input, 3, 1)
        
        info_grid.addWidget(QLabel("Insurance Company:"), 4, 0, 1, 2)
        self.insurance_input = QLineEdit()
        info_grid.addWidget(self.insurance_input, 5, 0, 1, 2)

        content_layout.addLayout(info_grid)
        content_layout.addSpacing(40)
        
        # --- MAIN ACTION BUTTONS (Side-by-Side) ---
        main_button_layout = QHBoxLayout()
        main_button_layout.setSpacing(20)
        main_button_layout.addStretch()

        self.btn_save_info = QPushButton("Save Personal Changes")
        self.btn_save_info.clicked.connect(self.save_personal_data)
        main_button_layout.addWidget(self.btn_save_info)
        
        self.btn_toggle_password = QPushButton("Change Password")
        self.btn_toggle_password.clicked.connect(self.toggle_password_section)
        main_button_layout.addWidget(self.btn_toggle_password)
        
        main_button_layout.addStretch()
        
        content_layout.addLayout(main_button_layout)
        content_layout.addSpacing(20)

        # --- PASSWORD CHANGE SECTION (Visible by default, but content hidden) ---
        self.password_frame = QFrame()
        self.password_frame.setObjectName("PasswordFrame")
        
        password_layout = QVBoxLayout(self.password_frame)
        
        # Frame for Current Password and Verify button
        self.old_password_frame = QFrame()
        old_password_layout = QVBoxLayout(self.old_password_frame)
        old_password_layout.addWidget(QLabel("Current Password:")) 
        self.old_password_input = QLineEdit()
        self.old_password_input.setEchoMode(QLineEdit.Password)
        old_password_layout.addWidget(self.old_password_input)
        
        self.btn_verify_password = self._create_styled_sub_button("Verify Current Password", self.verify_password)
        old_password_layout.addWidget(self.btn_verify_password)
        
        password_layout.addWidget(self.old_password_frame)

        # Frame for New/Confirm Passwords (initially hidden)
        self.new_password_frame = QFrame()
        new_password_layout = QVBoxLayout(self.new_password_frame)
        
        new_password_grid = QGridLayout()
        new_password_grid.setVerticalSpacing(15)
        new_password_grid.setHorizontalSpacing(25)
        
        new_password_grid.addWidget(QLabel("New Password:"), 0, 0)
        self.new_password_input = QLineEdit()
        self.new_password_input.setEchoMode(QLineEdit.Password)
        new_password_grid.addWidget(self.new_password_input, 1, 0)

        new_password_grid.addWidget(QLabel("Confirm New Password:"), 0, 1)
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        new_password_grid.addWidget(self.confirm_password_input, 1, 1)

        new_password_layout.addLayout(new_password_grid)
        
        self.btn_save_password = self._create_styled_sub_button("Save New Password", self.save_password_data)
        new_password_layout.addWidget(self.btn_save_password)
        
        password_layout.addWidget(self.new_password_frame)

        content_layout.addWidget(self.password_frame)
        content_layout.addStretch(1)
        main_content_layout.addWidget(container_frame)
        scroll_area.setWidget(main_content_widget)
        page_layout.addWidget(scroll_area)

    def _create_styled_sub_button(self, text, callback):
        button = QPushButton(text)
        button.clicked.connect(callback)
        button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white; 
                border: none;
                border-radius: 5px;
                padding: 8px 15px;
                font-size: 10pt;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5dade2;
            }
        """)
        return button


    # --- ACTION HANDLERS ---
    
    def toggle_password_section(self):
        """Toggles the visibility of the entire password change frame."""
        is_visible = self.password_frame.isVisible()
        self.password_frame.setVisible(not is_visible)
        if not is_visible:
            # When showing the section, reset and hide new password fields
            self.old_password_input.clear()
            self.new_password_input.clear()
            self.confirm_password_input.clear()
            self.new_password_frame.setVisible(False)

    def verify_password(self):
        """Validates the current password and reveals the new password fields."""
        # Fix: Ensure any leading/trailing whitespace is removed before verification
        old_password = self.old_password_input.text().strip()  
        
        if not old_password:
            QMessageBox.warning(self, "Validation Error", "Please enter your current password.")
            return

        hashed_password = self.current_user_data.get('password')
        if not hashed_password or not bcrypt.checkpw(old_password.encode('utf-8'), hashed_password.encode('utf-8')):
            QMessageBox.warning(self, "Validation Error", "Current password is incorrect.")
            self.old_password_input.clear()
            return
            
        # If verification is successful, show the new password fields
        self.new_password_frame.setVisible(True)
        QMessageBox.information(self, "Success", "Current password verified. You can now enter your new password.")
        self.old_password_input.setReadOnly(True)
        self.btn_verify_password.setEnabled(False)

    def save_personal_data(self):
        """Validates and saves name, surname, and insurance company data."""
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

        self.db_manager.update_user_data(
            self.user_id, 
            name=new_name, 
            surname=new_surname, 
            insurance_company=new_insurance
        )
        
        QMessageBox.information(self, "Success", "Personal information saved successfully.")
        
        self.load_user_data()
        self.profile_image_updated.emit(self.get_profile_image_path()) 

    def save_password_data(self):
        """Validates and saves the new password."""
        if self.user_id is None or self.db_manager is None:
            QMessageBox.critical(self, "Error", "User not logged in or DB not available.")
            return

        new_password = self.new_password_input.text()
        confirm_password = self.confirm_password_input.text()
        
        if not new_password or not confirm_password:
            QMessageBox.warning(self, "Validation Error", "New and confirmation password fields must be filled.")
            return
        
        if new_password != confirm_password:
            QMessageBox.warning(self, "Validation Error", "New password and confirmation do not match.")
            return
        
        if len(new_password) < 6:
            QMessageBox.warning(self, "Validation Error", "New password must be at least 6 characters long.")
            return
        
        # Hash and update the new password
        hashed_new_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        self.db_manager.update_user_data(self.user_id, password=hashed_new_password)
        
        QMessageBox.information(self, "Success", "Password changed successfully.")
        
        self.old_password_input.clear()
        self.new_password_input.clear()
        self.confirm_password_input.clear()
        self.password_frame.setVisible(False)
        self.new_password_frame.setVisible(False)
        self.old_password_input.setReadOnly(False)
        self.btn_verify_password.setEnabled(True)
        self.load_user_data()

    # --- HELPER METHODS ---

    def _apply_square_image_from_file(self, label, path, size):
        """Loads and crops image from file."""
        if not os.path.exists(path):
            return False
            
        pixmap = QPixmap(path)
        if pixmap.isNull(): return False
            
        pixmap = pixmap.scaled(size, size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        
        if pixmap.width() > size or pixmap.height() > size:
            x = (pixmap.width() - size) // 2
            y = (pixmap.height() - size) // 2
            pixmap = pixmap.copy(x, y, size, size)
            
        label.setPixmap(pixmap)
        return True

    def get_profile_image_path(self):
        """Standardized path for the user's avatar file."""
        if self.user_id is None:
            return None
        return os.path.join(PROFILES_DIR, f"{self.user_id}_avatar.png")

    def load_avatar(self):
        """Loads the avatar from the file system."""
        avatar_size = 100
        image_path = self.get_profile_image_path()
        
        if image_path and os.path.exists(image_path):
            if self._apply_square_image_from_file(self.avatar_label, image_path, avatar_size):
                return
            
        user_name = self.current_user_data.get('name') or self.current_user_data.get('email', '?')
        initial = user_name[0].upper()
        self.avatar_label.setText(initial)
        self.avatar_label.setPixmap(QPixmap())

    def update_user_id(self, new_user_id):
        """Updates the user ID and reloads data when navigating to the account page."""
        if self.user_id != new_user_id or not self.current_user_data:
            self.user_id = new_user_id
            self.load_user_data()

    def load_user_data(self):
        """Fetches user data from the database and populates the fields."""
        if self.user_id is None or self.db_manager is None:
            return

        self.current_user_data = self.db_manager.get_user_by_id(self.user_id)
        
        if self.current_user_data:
            self.email_input.setText(self.current_user_data.get('email', ''))
            self.name_input.setText(self.current_user_data.get('name', ''))
            self.surname_input.setText(self.current_user_data.get('surname', ''))
            self.insurance_input.setText(self.current_user_data.get('insurance_company', ''))
            
            self.old_password_input.clear()
            self.new_password_input.clear()
            self.confirm_password_input.clear()
            self.new_password_frame.setVisible(False)
            self.old_password_input.setReadOnly(False)
            self.btn_verify_password.setEnabled(True)

            self.load_avatar()
        else:
            QMessageBox.critical(self, "Error", "Could not load user data.")

    def upload_avatar(self):
        """Opens a file dialog to select a new avatar image and saves it."""
        if self.user_id is None:
            QMessageBox.warning(self, "Error", "User not logged in.")
            return

        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Avatar Image", "", 
            "Image Files (*.png *.jpg *.jpeg)"
        )
        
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
                pixmap_to_save = original_pixmap.scaled(avatar_size, avatar_size, 
                                                        Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
                
                if pixmap_to_save.width() > avatar_size or pixmap_to_save.height() > avatar_size:
                    x = (pixmap_to_save.width() - avatar_size) // 2
                    y = (pixmap_to_save.height() - avatar_size) // 2
                    pixmap_to_save = pixmap_to_save.copy(x, y, avatar_size, avatar_size)
                    
                if not pixmap_to_save.save(target_path, "PNG"):
                    QMessageBox.critical(self, "Save Error", f"Failed to save image to {target_path}.")
                    return
                
                self._apply_square_image_from_file(self.avatar_label, target_path, avatar_size)
                self.profile_image_updated.emit(target_path)
                QMessageBox.information(self, "Success", "Avatar uploaded and saved.")

            except Exception as e:
                QMessageBox.critical(self, "Error", f"An error occurred during image processing: {e}")
import os
import sys
import trimesh
import pyvista as pv
from pyvistaqt import QtInteractor
import numpy as np
import shutil
import io
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QFileDialog, QPushButton, QLabel, QMessageBox,
    QProgressBar, QInputDialog, QFrame, QSizePolicy, QAction, QMenu, QApplication
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QRect
from PyQt5.QtGui import QFont, QColor, QIcon, QPixmap

# Ensure the odm_logic.py file is accessible
from odm.odm_logic import ODMProcessor

TARGET_GLB_FILENAME = 'odm_textured_model_geo.glb'
DEFAULT_START_FOLDER = os.path.dirname(os.path.abspath(__file__))

class GLBViewerApp(QWidget):
    def __init__(self, parent=None, db_manager=None, user_id=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.user_id = user_id
        self.selected_images_folder = None
        self.selected_glb_folder = None
        self.odm_thread = None
        self.viewer_maximized = False

        # PAGE: fully transparent; let MainWindow's global background show through
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent; color: #EAF2FF; font-family: Arial;")

        # --- Header ---
        self.title_label = QLabel("3D Model Tool")
        self.title_label.setFont(QFont("Arial", 28, QFont.Bold))
        self.title_label.setStyleSheet("color: #4CB3FF; background: transparent;")

        # --- Source pickers (translucent panels) ---
        self.source_box = self._create_file_selector_box("Image/Video Source", self.browse_source_folder)
        self.glb_box = self._create_file_selector_box("3D Model Source", self.browse_glb_folder)
        
        # --- Action buttons ---
        self.create_model_button = self._create_styled_button("Create 3D Model", self.start_odm_process)
        self.display_model_button = self._create_styled_button("Display 3D Model", self.display_model)
        self.create_model_button.setEnabled(False)
        self.display_model_button.setEnabled(False)

        # --- Progress ---
        self.progress_bar = QProgressBar(self)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 8px;
                text-align: center;
                background-color: rgba(0,0,0,0.35);
                color: #EAF2FF;
                padding: 4px;
            }
            QProgressBar::chunk {
                background-color: #3498db;
                border-radius: 6px;
            }
        """)

        # --- Viewer panel (translucent frame; the render area can be black/white) ---
        self.viewer_frame = QFrame()
        self.viewer_frame.setFrameShape(QFrame.StyledPanel)
        self.viewer_frame.setFrameShadow(QFrame.Sunken)
        self.viewer_frame.setStyleSheet("""
            QFrame {
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 12px;
                background-color: rgba(0,0,0,0.38);
            }
        """)

        self.viewer = QtInteractor(self.viewer_frame)
        self.viewer.set_background('black')
        self.viewer.camera_light = True
        self.viewer.show_axes()

        # --- Footer controls ---
        self.save_button = self._create_styled_button("Save", self.save_displayed_model_dialog)
        self.save_button.setEnabled(False)
        
        self.maximize_viewer_button = self._create_styled_button("Maximize Viewer", self.toggle_viewer_maximize)
        self.background_button = self._create_styled_button("Background Color", self.show_background_menu)

        # --- Layout ---
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setSpacing(20)
        self.main_layout.setContentsMargins(24, 24, 24, 24)

        header_layout = QHBoxLayout()
        header_layout.addStretch()
        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        self.main_layout.addLayout(header_layout)

        self.controls_layout = QHBoxLayout()
        self.controls_layout.setSpacing(20)
        self.controls_layout.addWidget(self.source_box, 1)
        self.controls_layout.addWidget(self.glb_box, 1)
        self.main_layout.addLayout(self.controls_layout)

        self.button_layout = QHBoxLayout()
        self.button_layout.addStretch()
        self.button_layout.addWidget(self.create_model_button)
        self.button_layout.addWidget(self.display_model_button)
        self.button_layout.addStretch()
        self.main_layout.addLayout(self.button_layout)
        
        self.main_layout.addWidget(self.progress_bar)

        viewer_frame_layout = QVBoxLayout(self.viewer_frame)
        viewer_frame_layout.setContentsMargins(6, 6, 6, 6)
        viewer_frame_layout.addWidget(self.viewer.interactor)
        self.main_layout.addWidget(self.viewer_frame, 1)
        
        self.viewer_controls_layout = QHBoxLayout()
        self.viewer_controls_layout.addStretch()
        self.viewer_controls_layout.addWidget(self.save_button)
        self.viewer_controls_layout.addWidget(self.background_button)
        self.viewer_controls_layout.addWidget(self.maximize_viewer_button)
        self.viewer_controls_layout.addStretch()
        self.main_layout.addLayout(self.viewer_controls_layout)
        
        self.resize(1000, 800)
    
    def _create_file_selector_box(self, title, callback):
        box_widget = QWidget()
        box_widget.setMinimumSize(250, 100)
        # translucent container — remove visible border outline
        box_widget.setAttribute(Qt.WA_StyledBackground, True)
        box_widget.setStyleSheet("""
            QWidget {
                border: none;                         /* <-- minor change: no outer border */
                border-radius: 10px;
                background-color: rgba(0,0,0,0.35);   /* keep the glassy panel */
            }
        """)
        
        layout = QVBoxLayout(box_widget)
        layout.setSpacing(6)
        layout.setContentsMargins(12, 12, 12, 12)
        
        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Arial", 11, QFont.Bold))
        title_label.setStyleSheet("color: #CFE6FF; background: transparent;")

        path_label = QLabel("No folder selected.")
        path_label.setAlignment(Qt.AlignCenter)
        path_label.setFont(QFont("Arial", 9))
        path_label.setStyleSheet("color: #A9B6C5; background: transparent;")
        
        browse_button = QPushButton("Browse")
        browse_button.setFixedSize(100, 30)
        browse_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 6px 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5dade2;
            }
        """)
        browse_button.clicked.connect(callback)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(browse_button)
        button_layout.addStretch()

        layout.addWidget(title_label)
        layout.addWidget(path_label)
        layout.addLayout(button_layout)

        box_widget.path_label = path_label
        return box_widget

    def _create_styled_button(self, text, callback):
        button = QPushButton(text)
        button.clicked.connect(callback)
        button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 22px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #5dade2; }
            QPushButton:disabled {
                background-color: #5d6d7e;
                color: #aeb6bf;
            }
        """)
        return button

    # --- File selection ---
    def browse_source_folder(self):
        folder_path = QFileDialog.getExistingDirectory(self, "Select Images/Videos Folder", DEFAULT_START_FOLDER)
        if folder_path:
            self.selected_images_folder = folder_path
            self.create_model_button.setEnabled(True)
            self.source_box.path_label.setText(f"{os.path.basename(folder_path)}")
            self.source_box.path_label.setStyleSheet("color: #4CB3FF; font-weight: bold; background: transparent;")
            
    def browse_glb_folder(self):
        folder_path = QFileDialog.getExistingDirectory(self, "Select 3D Model Folder", DEFAULT_START_FOLDER)
        if folder_path:
            self.selected_glb_folder = folder_path
            expected_glb_path = os.path.join(self.selected_glb_folder, 'odm_texturing', TARGET_GLB_FILENAME)
            
            if os.path.exists(expected_glb_path):
                self.display_model_button.setEnabled(True)
                self.glb_box.path_label.setText("File found!")
                self.glb_box.path_label.setStyleSheet("color: #2ecc71; font-weight: bold; background: transparent;")
            else:
                self.display_model_button.setEnabled(False)
                self.glb_box.path_label.setText("File not found!")
                self.glb_box.path_label.setStyleSheet("color: #e74c3c; font-weight: bold; background: transparent;")
                QMessageBox.warning(self, "File Not Found", f"The GLB model '{TARGET_GLB_FILENAME}' was not found in the selected folder.")
    
    # --- Display / ODM pipeline ---
    def display_model(self):
        if not self.selected_glb_folder:
            QMessageBox.warning(self, "No Folder Selected", "Please select a folder with the GLB model first.")
            return
            
        model_path = os.path.join(self.selected_glb_folder, 'odm_texturing', TARGET_GLB_FILENAME)
        self.load_model_from_file(model_path)

    def start_odm_process(self):
        if not os.path.isdir(self.selected_images_folder):
            QMessageBox.critical(self, "Invalid Path", "Please select a valid folder containing images/videos.")
            return

        self.progress_bar.setVisible(True)
        self.create_model_button.setEnabled(False)
        self.display_model_button.setEnabled(False)
        self.save_button.setEnabled(False)
        
        self.odm_thread = ODMProcessor(self.selected_images_folder)
        self.odm_thread.progress_updated.connect(self.update_progress_bar)
        self.odm_thread.processFinished.connect(self.on_odm_finished)
        self.odm_thread.processError.connect(self.on_odm_error)
        self.odm_thread.start()

    def update_progress_bar(self, value):
        self.progress_bar.setValue(value)

    def on_odm_finished(self, glb_path):
        self.progress_bar.setValue(100)
        self.progress_bar.setVisible(False)
        
        self.selected_glb_folder = os.path.dirname(os.path.dirname(glb_path))
        self.load_model_from_file(glb_path)
        
        self.create_model_button.setEnabled(True)
        self.display_model_button.setEnabled(True)
        QMessageBox.information(self, "Success", "The model was successfully created and displayed!")
        self.glb_box.path_label.setText("File created!")
        self.glb_box.path_label.setStyleSheet("color: #2ecc71; font-weight: bold; background: transparent;")

    def on_odm_error(self, message):
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        QMessageBox.critical(self, "Process Error", message)
        self.create_model_button.setEnabled(True)
        self.display_model_button.setEnabled(True)
        self.save_button.setEnabled(False)

    # --- Viewer loading ---
    def load_model_from_file(self, model_path):
        if not os.path.exists(model_path):
            print(f"Error: The target model file '{model_path}' was not found.")
            self.viewer.clear()
            self.viewer.show()
            self.save_button.setEnabled(False)
            return

        try:
            self.viewer.clear()
            tm_scene = trimesh.load(model_path, force='scene')
            if tm_scene is None:
                self.save_button.setEnabled(False)
                return

            for node_name, tm_geometry in tm_scene.geometry.items():
                if isinstance(tm_geometry, trimesh.Trimesh):
                    pv_mesh = pv.wrap(tm_geometry)
                    if tm_geometry.visual and tm_geometry.visual.uv is not None and \
                        isinstance(tm_geometry.visual.material, trimesh.visual.material.PBRMaterial) and \
                        tm_geometry.visual.material.baseColorTexture is not None:
                        pil_image = tm_geometry.visual.material.baseColorTexture
                        texture_array = np.array(pil_image)
                        self.viewer.add_mesh(pv_mesh, texture=texture_array, name=node_name, show_edges=False)
                    else:
                        self.viewer.add_mesh(pv_mesh, color='lightgray', name=node_name, show_edges=True)

            self.viewer.camera_set = True
            
            bounds = self.viewer.bounds
            model_size = max(bounds[1] - bounds[0], bounds[3] - bounds[2], bounds[5] - bounds[4])
            
            camera = self.viewer.camera
            camera.clipping_range = (model_size * 0.01, model_size * 2)
            
            self.viewer.show()
            self.save_button.setEnabled(True)
        except Exception as e:
            self.save_button.setEnabled(False)
            print(f"Error loading model: {e}")

    # --- Save to DB ---
    def save_displayed_model_dialog(self):
        if not self.selected_glb_folder:
            QMessageBox.warning(self, "No Model to Save", "No GLB model has been loaded yet.")
            return

        source_path = os.path.join(self.selected_glb_folder, 'odm_texturing', TARGET_GLB_FILENAME)
        text, ok = QInputDialog.getText(self, 'Save Model', 'Enter a name for the model:')
        
        if ok and text:
            model_name = "".join([c for c in text if c.isalnum() or c in (' ', '_')]).rstrip()
            if not model_name:
                QMessageBox.warning(self, "Invalid Name", "The name cannot be empty or contain only special characters.")
                return

            if self.db_manager and self.user_id:
                try:
                    with open(source_path, 'rb') as f:
                        model_data = f.read()

                    if self.db_manager.save_glb_file(self.user_id, model_name, model_data):
                        QMessageBox.information(self, "Success", f"Model '{model_name}' successfully saved to the database!")
                    else:
                        QMessageBox.critical(self, "Save Error", "Failed to save the model to the database.")
                except Exception as e:
                    QMessageBox.critical(self, "Save Error", f"Failed to read the model file.\nError: {e}")
            else:
                QMessageBox.critical(self, "Error", "Database connection or user ID is missing. Cannot save model.")

    # --- Viewer background menu ---
    def show_background_menu(self):
        menu = QMenu(self)
        
        black_action = QAction("Black", self)
        black_action.triggered.connect(lambda: self.set_viewer_background_color('black'))
        menu.addAction(black_action)
        
        white_action = QAction("White", self)
        white_action.triggered.connect(lambda: self.set_viewer_background_color('white'))
        menu.addAction(white_action)
        
        dark_blue_action = QAction("Dark Blue", self)
        dark_blue_action.triggered.connect(lambda: self.set_viewer_background_color((0.17, 0.24, 0.31)))
        menu.addAction(dark_blue_action)

        menu.exec_(self.background_button.mapToGlobal(self.background_button.rect().bottomLeft()))

    def set_viewer_background_color(self, color):
        self.viewer.set_background(color)
        self.viewer.update()

    # --- Maximize viewer panel only (keeps translucent styling) ---
    def toggle_viewer_maximize(self):
        if not self.viewer_maximized:
            self.title_label.hide()
            self.source_box.hide()
            self.glb_box.hide()
            self.create_model_button.hide()
            self.display_model_button.hide()
            self.progress_bar.hide()
            self.save_button.hide()
            self.background_button.hide()
            
            self.main_layout.setStretch(self.main_layout.indexOf(self.viewer_frame), 100)
            
            self.maximize_viewer_button.setText("Restore Viewer")
            self.viewer_maximized = True
        else:
            self.title_label.show()
            self.source_box.show()
            self.glb_box.show()
            self.create_model_button.show()
            self.display_model_button.show()
            self.progress_bar.show()
            self.save_button.show()
            self.background_button.show()
            
            self.main_layout.setStretch(self.main_layout.indexOf(self.viewer_frame), 1)

            self.maximize_viewer_button.setText("Maximize Viewer")
            self.viewer_maximized = False




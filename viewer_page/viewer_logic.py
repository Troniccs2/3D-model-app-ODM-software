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
    QFileDialog, QPushButton, QLabel, QLineEdit,
    QMessageBox, QProgressBar, QInputDialog
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal

from odm.odm_logic import ODMProcessor

TARGET_GLB_FILENAME = 'odm_textured_model_geo.glb'
DEFAULT_START_FOLDER = os.path.dirname(os.path.abspath(__file__))

class GLBViewerApp(QWidget):
    goto_home_signal = pyqtSignal()
    goto_saved_models_signal = pyqtSignal()
    
    def __init__(self, parent=None, db_manager=None, user_id=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.user_id = user_id
        self.main_layout = QVBoxLayout(self)

        nav_layout = QHBoxLayout()
        self.btn_home = QPushButton("Home")
        self.open_saved_models_button = QPushButton("Open Saved Models")
        
        self.btn_home.clicked.connect(self.goto_home_signal.emit)
        self.open_saved_models_button.clicked.connect(self.goto_saved_models_signal.emit)
        
        nav_layout.addWidget(self.btn_home)
        nav_layout.addWidget(self.open_saved_models_button)
        self.main_layout.addLayout(nav_layout)

        self.odm_controls_layout = QHBoxLayout()
        self.images_folder_label = QLabel("Images Folder:")
        self.images_folder_path_display = QLineEdit("No images folder selected")
        self.images_folder_path_display.setReadOnly(True)
        self.select_images_folder_button = QPushButton("Browse")
        self.select_images_folder_button.clicked.connect(self.select_images_folder_dialog)
        self.odm_process_button = QPushButton("Run ODM & Convert to GLB")
        self.odm_process_button.clicked.connect(self.start_odm_process)
        self.odm_process_button.setEnabled(False)
        self.odm_controls_layout.addWidget(self.images_folder_label)
        self.odm_controls_layout.addWidget(self.images_folder_path_display)
        self.odm_controls_layout.addWidget(self.select_images_folder_button)
        self.odm_controls_layout.addWidget(self.odm_process_button)
        self.main_layout.addLayout(self.odm_controls_layout)

        self.progress_bar = QProgressBar(self)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        self.main_layout.addWidget(self.progress_bar)
        
        self.viewer_controls_layout = QHBoxLayout()
        self.viewer_controls_layout.addWidget(QLabel("GLB Model to View:"))
        self.glb_folder_path_display = QLineEdit("No GLB folder selected")
        self.glb_folder_path_display.setReadOnly(True)
        self.viewer_controls_layout.addWidget(self.glb_folder_path_display)
        self.select_glb_folder_button = QPushButton("Browse GLB Folder")
        self.select_glb_folder_button.clicked.connect(self.select_glb_folder_dialog)
        self.viewer_controls_layout.addWidget(self.select_glb_folder_button)
        self.display_button = QPushButton("Display GLB Model")
        self.display_button.clicked.connect(self.display_model_from_selected_folder)
        self.display_button.setEnabled(False)
        self.viewer_controls_layout.addWidget(self.display_button)
        
        self.save_button = QPushButton("Save Displayed GLB")
        self.save_button.clicked.connect(self.save_displayed_model_dialog)
        self.save_button.setEnabled(False)
        self.viewer_controls_layout.addWidget(self.save_button)

        self.front_view_button = QPushButton("Front View")
        self.front_view_button.clicked.connect(self.set_front_view)
        self.viewer_controls_layout.addWidget(self.front_view_button)

        self.top_view_button = QPushButton("Top View")
        self.top_view_button.clicked.connect(self.set_top_view)
        self.viewer_controls_layout.addWidget(self.top_view_button)

        self.side_view_button = QPushButton("Side View")
        self.side_view_button.clicked.connect(self.set_side_view)
        self.viewer_controls_layout.addWidget(self.side_view_button)
        
        self.main_layout.addLayout(self.viewer_controls_layout)
        
        self.viewer = QtInteractor(self)
        self.main_layout.addWidget(self.viewer.interactor)
        self.viewer.set_background('darkgray')
        self.viewer.show_axes()

        self.selected_glb_folder = None
        self.odm_thread = None

    def select_images_folder_dialog(self):
        folder_path = QFileDialog.getExistingDirectory(self, "Select Images Folder", DEFAULT_START_FOLDER)
        if folder_path:
            self.images_folder_path_display.setText(folder_path)
            self.odm_process_button.setEnabled(True)
        else:
            self.images_folder_path_display.setText("No images folder selected")
            self.odm_process_button.setEnabled(False)

    def start_odm_process(self):
        image_folder_path = self.images_folder_path_display.text()
        if not os.path.isdir(image_folder_path):
            QMessageBox.critical(self, "Invalid Path", "Please select a valid folder containing images first.")
            return

        self.progress_bar.setVisible(True)
        self.odm_process_button.setEnabled(False)
        self.select_images_folder_button.setEnabled(False)
        self.display_button.setEnabled(False)
        self.save_button.setEnabled(False)
        
        self.odm_thread = ODMProcessor(image_folder_path)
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
        self.glb_folder_path_display.setText(self.selected_glb_folder)
        self.load_model_from_file(glb_path)
        
        self.odm_process_button.setEnabled(True)
        self.select_images_folder_button.setEnabled(True)
        self.display_button.setEnabled(True)
        
        QMessageBox.information(self, "Success", "The model was successfully created and displayed!")
        
    def on_odm_error(self, message):
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        QMessageBox.critical(self, "Process Error", message)
        
        self.odm_process_button.setEnabled(True)
        self.select_images_folder_button.setEnabled(True)
        self.display_button.setEnabled(True)
        self.save_button.setEnabled(False)

    def select_glb_folder_dialog(self):
        folder_path = QFileDialog.getExistingDirectory(self, "Select Folder Containing GLB Model", DEFAULT_START_FOLDER)
        if folder_path:
            expected_glb_path = os.path.join(folder_path, 'odm_texturing', TARGET_GLB_FILENAME)
            
            if not os.path.exists(expected_glb_path):
                QMessageBox.warning(self, "Warning", f"'{TARGET_GLB_FILENAME}' not found in selected folder.")
                self.display_button.setEnabled(False)
                self.save_button.setEnabled(False)
            else:
                self.selected_glb_folder = folder_path
                self.glb_folder_path_display.setText(folder_path)
                self.display_button.setEnabled(True)
                self.save_button.setEnabled(True)
        else:
            self.selected_glb_folder = None
            self.glb_folder_path_display.setText("No GLB folder selected")
            self.display_button.setEnabled(False)
            self.save_button.setEnabled(False)

    def display_model_from_selected_folder(self):
        if not self.selected_glb_folder:
            QMessageBox.warning(self, "No Folder Selected", "Please select a folder first.")
            return
        
        model_path = os.path.join(self.selected_glb_folder, 'odm_texturing', TARGET_GLB_FILENAME)
        self.load_model_from_file(model_path)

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
            self.viewer.show()
            self.save_button.setEnabled(True)
        except Exception as e:
            self.save_button.setEnabled(False)
            print(f"Error loading model: {e}")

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
                
    def set_front_view(self):
        self.viewer.camera_position = 'xy'
        self.viewer.reset_camera()
        self.viewer.show()

    def set_top_view(self):
        self.viewer.camera_position = 'xz'
        self.viewer.reset_camera()
        self.viewer.show()

    def set_side_view(self):
        self.viewer.camera_position = 'yz'
        self.viewer.reset_camera()
        self.viewer.show()
import os
import sys
import trimesh
import pyvista as pv
from pyvistaqt import QtInteractor
from PIL import Image
import numpy as np 

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout,
    QWidget, QFileDialog, QPushButton, QLabel, QLineEdit, QStatusBar, 
    QMessageBox, QProgressBar
)
from PyQt5.QtCore import Qt, QTimer

from odm_logic import ODMProcessor

# --- Configuration ---
TARGET_GLB_FILENAME = 'odm_textured_model_geo.glb'
DEFAULT_START_FOLDER = os.path.dirname(os.path.abspath(__file__))

class GLBViewerApp(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("GLB Folder Viewer")
        self.setGeometry(100, 100, 1200, 800)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)

        # --- ODM Process Controls ---
        self.odm_controls_layout = QHBoxLayout()

        self.images_folder_label = QLabel("Images Folder:")
        self.images_folder_path_display = QLineEdit("No images folder selected")
        self.images_folder_path_display.setReadOnly(True)

        self.select_images_folder_button = QPushButton("Browse")
        self.select_images_folder_button.clicked.connect(self.select_images_folder_dialog)
        
        self.odm_process_button = QPushButton("Run ODM & Convert to GLB")
        self.odm_process_button.clicked.connect(self.start_odm_process)
        self.odm_process_button.setEnabled(False) # Initially disabled

        self.odm_controls_layout.addWidget(self.images_folder_label)
        self.odm_controls_layout.addWidget(self.images_folder_path_display)
        self.odm_controls_layout.addWidget(self.select_images_folder_button)
        self.odm_controls_layout.addWidget(self.odm_process_button)
        self.main_layout.addLayout(self.odm_controls_layout)

        # Add a progress bar (NEW)
        self.progress_bar = QProgressBar(self)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False) # Hide it initially
        self.main_layout.addWidget(self.progress_bar)
        
        # --- GLB Viewer Section ---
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
        self.main_layout.addLayout(self.viewer_controls_layout)
        
        self.viewer = QtInteractor(self.central_widget)
        self.main_layout.addWidget(self.viewer.interactor)
        self.viewer.set_background('darkgray')
        self.viewer.show_axes()

        self.selected_glb_folder = None
        self.odm_thread = None

        # --- Status Bar ---
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.update_status("Ready to select a folder with images.")

    def update_status(self, message):
        self.statusBar.showMessage(message)
        QApplication.processEvents()
        
    def select_images_folder_dialog(self):
        folder_path = QFileDialog.getExistingDirectory(self, "Select Images Folder", DEFAULT_START_FOLDER)
        if folder_path:
            self.images_folder_path_display.setText(folder_path)
            self.odm_process_button.setEnabled(True)
            self.update_status(f"Images folder selected: {folder_path}. Ready to start ODM process.")
        else:
            self.images_folder_path_display.setText("No images folder selected")
            self.odm_process_button.setEnabled(False)
            self.update_status("Images folder selection cancelled.")

    def start_odm_process(self):
        image_folder_path = self.images_folder_path_display.text()
        
        if not os.path.isdir(image_folder_path):
            QMessageBox.critical(self, "Invalid Path", "Please select a valid folder containing images first.")
            return

        self.update_status("Starting ODM process. Please wait...")
        self.progress_bar.setVisible(True)
        self.odm_process_button.setEnabled(False)
        self.select_images_folder_button.setEnabled(False)
        self.display_button.setEnabled(False)
        
        self.odm_thread = ODMProcessor(image_folder_path)
        
        self.odm_thread.progress_updated.connect(self.update_progress_bar)

        self.odm_thread.processFinished.connect(self.on_odm_finished)
        self.odm_thread.processError.connect(self.on_odm_error)
        
        self.odm_thread.start()

    def update_progress_bar(self, value):
        self.progress_bar.setValue(value)

    def on_odm_finished(self, glb_path):
        self.update_status("ODM process complete! Loading the new model...")
        self.progress_bar.setValue(100)
        self.progress_bar.setVisible(False)
        
        # This function is now simpler and more robust
        self.selected_glb_folder = os.path.dirname(glb_path)
        self.glb_folder_path_display.setText(self.selected_glb_folder)
        self.load_model(glb_path)
        
        self.odm_process_button.setEnabled(True)
        self.select_images_folder_button.setEnabled(True)
        self.display_button.setEnabled(True)
        
        QMessageBox.information(self, "Success", "The model was successfully created and displayed!")
        
    def on_odm_error(self, message):
        self.update_status(f"Error: {message}")
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        QMessageBox.critical(self, "Process Error", message)
        
        self.odm_process_button.setEnabled(True)
        self.select_images_folder_button.setEnabled(True)
        self.display_button.setEnabled(True)
        
    def select_glb_folder_dialog(self, glb_path):
        folder_path = QFileDialog.getExistingDirectory(self, "Select Folder Containing GLB Model", DEFAULT_START_FOLDER)
        if folder_path:
            # We now check if the selected folder is the final one, or if we need to add a subfolder
            if os.path.basename(folder_path) == 'odm_texturing':
                expected_glb_path = os.path.join(folder_path, TARGET_GLB_FILENAME)
            else:
                expected_glb_path = os.path.join(folder_path, 'odm_texturing', TARGET_GLB_FILENAME)
                
            if not os.path.exists(expected_glb_path):
                self.update_status(f"Warning: '{TARGET_GLB_FILENAME}' not found in selected folder.")
                self.display_button.setEnabled(False)
            else:
                self.selected_glb_folder = folder_path
                self.glb_folder_path_display.setText(folder_path)
                self.display_button.setEnabled(True)
                self.update_status(f"Selected folder: {self.selected_glb_folder}. Click 'Display GLB Model'.")

        else:
            self.selected_glb_folder = None
            self.glb_folder_path_display.setText("No GLB folder selected")
            self.display_button.setEnabled(False)
            self.update_status("Folder selection cancelled.")

    def display_model_from_selected_folder(self):
        if not self.selected_glb_folder:
            self.update_status("Please select a folder first.")
            return
        
        # We now check if the selected folder is the final one, or if we need to add a subfolder
        if os.path.basename(self.selected_glb_folder) == 'odm_texturing':
            model_path = os.path.join(self.selected_glb_folder, TARGET_GLB_FILENAME)
        else:
            model_path = os.path.join(self.selected_glb_folder, 'odm_texturing', TARGET_GLB_FILENAME)

        self.load_model(model_path)

    def load_model(self, model_path):
        if not os.path.exists(model_path):
            print(f"Error: The target model file '{model_path}' was not found.")
            self.viewer.clear()
            self.viewer.show()
            self.update_status(f"Error: Model file not found: {os.path.basename(model_path)}")
            return

        print(f"Loading model: {model_path}...")
        self.update_status(f"Loading {os.path.basename(model_path)}...")
        try:
            self.viewer.clear()
            tm_scene = trimesh.load(model_path, force='scene')
            if tm_scene is None:
                print(f"Error: Trimesh failed to load '{model_path}'.")
                self.update_status(f"Error: Failed to load {os.path.basename(model_path)}")
                return
            print("Converting Trimesh scene to PyVista...")
            self.update_status("Converting model for display...")
            for node_name, tm_geometry in tm_scene.geometry.items():
                if isinstance(tm_geometry, trimesh.Trimesh):
                    pv_mesh = pv.wrap(tm_geometry)
                    if tm_geometry.visual and tm_geometry.visual.uv is not None and \
                       isinstance(tm_geometry.visual.material, trimesh.visual.material.PBRMaterial) and \
                       tm_geometry.visual.material.baseColorTexture is not None:
                        pil_image = tm_geometry.visual.material.baseColorTexture
                        texture_array = np.array(pil_image)
                        self.viewer.add_mesh(pv_mesh, texture=texture_array, name=node_name, show_edges=False)
                        print(f"  Added textured mesh: {node_name}")
                    elif tm_geometry.visual and tm_geometry.visual.vertex_colors is not None:
                        self.viewer.add_mesh(pv_mesh, color=tm_geometry.visual.vertex_colors, name=node_name, show_edges=False)
                        print(f"  Added mesh with vertex colors: {node_name}")
                    else:
                        self.viewer.add_mesh(pv_mesh, color='lightgray', name=node_name, show_edges=True)
                        print(f"  Added untextured mesh: {node_name}")
            self.viewer.camera_set = True
            self.viewer.show()
            print(f"Successfully loaded and displayed: {model_path}")
            self.update_status(f"Displayed: {os.path.basename(model_path)}")
        except Exception as e:
            print(f"\nAn error occurred loading or displaying the model: {e}")
            import traceback
            traceback.print_exc()
            self.update_status(f"Error displaying model. See console. Error: {str(e)}")

    def closeEvent(self, event):
        self.viewer.close()
        super().closeEvent(event)
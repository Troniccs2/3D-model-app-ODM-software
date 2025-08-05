# viewer_logic.py

import os
import sys
import trimesh
import pyvista as pv
from pyvistaqt import QtInteractor
from PIL import Image
import numpy as np # Still needed for converting PIL Image to NumPy array for PyVista

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout,
    QWidget, QFileDialog, QPushButton, QLabel, QLineEdit, QStatusBar
)
from PyQt5.QtCore import Qt, QTimer

# --- Configuration ---
# The specific GLB filename the app will look for within the selected folder
TARGET_GLB_FILENAME = 'odm_textured_model_geo.glb' # Or 'your_model.glb', whatever your primary GLB is named

# Default folder to start the file dialog in (e.g., current script directory)
DEFAULT_START_FOLDER = os.path.dirname(os.path.abspath(__file__))


class GLBViewerApp(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("GLB Folder Viewer")
        self.setGeometry(100, 100, 1200, 800)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)

        # --- Folder Selection UI ---
        self.folder_selection_layout = QHBoxLayout()

        # Labels reverted for clarity
        self.folder_label = QLabel("Selected GLB Folder:")
        self.folder_path_display = QLineEdit("No folder selected")
        self.folder_path_display.setReadOnly(True)

        # Button text reverted
        self.select_folder_button = QPushButton("Select Folder")
        self.select_folder_button.clicked.connect(self.select_glb_folder_dialog)

        self.folder_selection_layout.addWidget(self.folder_label)
        self.folder_selection_layout.addWidget(self.folder_path_display)
        self.folder_selection_layout.addWidget(self.select_folder_button)
        self.main_layout.addLayout(self.folder_selection_layout)

        # --- Display Button ---
        # Button text reverted
        self.display_button = QPushButton("Display GLB Model")
        self.display_button.clicked.connect(self.display_model_from_selected_folder)
        self.display_button.setEnabled(False) # Disable until a folder is selected
        self.main_layout.addWidget(self.display_button)

        # --- PyVista Viewer ---
        self.viewer = QtInteractor(self.central_widget)
        self.main_layout.addWidget(self.viewer.interactor)

        # Initialize the viewer with a background color and axes
        self.viewer.set_background('darkgray')
        self.viewer.show_axes()

        self.selected_glb_folder = None # To store the path of the selected folder

        # --- Status Bar ---
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.update_status("Ready to select GLB folder.")

        # Optional: Load default GLB on startup if it's in the app's directory
        default_glb_path = os.path.join(DEFAULT_START_FOLDER, TARGET_GLB_FILENAME)
        if os.path.exists(default_glb_path):
            self.folder_path_display.setText(DEFAULT_START_FOLDER) # Show default path
            self.selected_glb_folder = DEFAULT_START_FOLDER # Pretend this is the selected folder
            self.display_button.setEnabled(True) # Enable display button
            self.display_model_from_selected_folder() # Automatically display it on startup


    def update_status(self, message):
        """Updates the status bar message and ensures UI responsiveness."""
        self.statusBar.showMessage(message)
        QApplication.processEvents() # Process pending events to update UI immediately

    def select_glb_folder_dialog(self):
        """Opens a dialog to select a folder containing the target GLB file."""
        folder_path = QFileDialog.getExistingDirectory(self, "Select Folder Containing GLB Model", DEFAULT_START_FOLDER)
        if folder_path:
            # Check if the target GLB file exists in the selected folder
            expected_glb_path = os.path.join(folder_path, TARGET_GLB_FILENAME)
            if not os.path.exists(expected_glb_path):
                self.update_status(f"Warning: '{TARGET_GLB_FILENAME}' not found in selected folder. Please ensure it's present.")

            self.selected_glb_folder = folder_path
            self.folder_path_display.setText(folder_path)
            self.display_button.setEnabled(True)
            self.update_status(f"Selected folder: {self.selected_glb_folder}. Click 'Display GLB Model'.")
            print(f"Selected GLB folder: {self.selected_glb_folder}")
        else:
            self.selected_glb_folder = None
            self.folder_path_display.setText("No folder selected")
            self.display_button.setEnabled(False)
            self.update_status("Folder selection cancelled.")

    def display_model_from_selected_folder(self):
        """Attempts to load and display the GLB model from the selected folder."""
        if not self.selected_glb_folder:
            self.update_status("Please select a folder first.")
            return

        model_path = os.path.join(self.selected_glb_folder, TARGET_GLB_FILENAME)
        self.load_model(model_path)


    # --- The run_odm and convert_obj_to_glb_with_blender methods have been REMOVED ---


    def load_model(self, model_path):
        """Loads and displays a 3D model (GLB) using Trimesh and PyVista."""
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

                    # Check for PBR materials with base color textures
                    if tm_geometry.visual and tm_geometry.visual.uv is not None and \
                       isinstance(tm_geometry.visual.material, trimesh.visual.material.PBRMaterial) and \
                       tm_geometry.visual.material.baseColorTexture is not None:

                        pil_image = tm_geometry.visual.material.baseColorTexture
                        # FIX: Convert PIL Image to a NumPy array for PyVista
                        texture_array = np.array(pil_image)
                        self.viewer.add_mesh(pv_mesh, texture=texture_array, name=node_name, show_edges=False)
                        print(f"  Added textured mesh: {node_name}")
                    # Check for vertex colors
                    elif tm_geometry.visual and tm_geometry.visual.vertex_colors is not None:
                         # PyVista's add_mesh can take color as (N, 3) or (N, 4) array
                         self.viewer.add_mesh(pv_mesh, color=tm_geometry.visual.vertex_colors, name=node_name, show_edges=False)
                         print(f"  Added mesh with vertex colors: {node_name}")
                    # Default for untextured meshes
                    else:
                        self.viewer.add_mesh(pv_mesh, color='lightgray', name=node_name, show_edges=True)
                        print(f"  Added untextured mesh: {node_name}")

            self.viewer.camera_set = True # Auto-adjust camera to fit the model
            self.viewer.show() # Render the viewer

            print(f"Successfully loaded and displayed: {model_path}")
            self.update_status(f"Displayed: {os.path.basename(model_path)}")

        except Exception as e:
            print(f"\nAn error occurred loading or displaying the model: {e}")
            import traceback
            traceback.print_exc()
            self.update_status(f"Error displaying model. See console. Error: {str(e)}")


    def closeEvent(self, event):
        """Clean up the PyVista viewer when the app closes."""
        self.viewer.close()
        super().closeEvent(event)
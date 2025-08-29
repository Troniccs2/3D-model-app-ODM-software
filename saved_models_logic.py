import os
import trimesh
import pyvista as pv
from pyvistaqt import QtInteractor
import numpy as np
import shutil
import json

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QInputDialog, QFrame,
    QScrollArea, QListWidget, QListWidgetItem,
    QMessageBox
)
from PyQt5.QtCore import Qt

# --- Configuration ---
SAVED_MODELS_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved_models")
DESCRIPTIONS_FILE = os.path.join(SAVED_MODELS_FOLDER, "descriptions.json")

# --- Custom Widget for Saved Models ---
class SavedModelWidget(QFrame):
    def __init__(self, filename, descriptions_dict, parent=None):
        super().__init__(parent)
        self.filename = filename
        self.descriptions_dict = descriptions_dict
        self.setFrameShape(QFrame.StyledPanel)
        self.setFrameShadow(QFrame.Raised)
        self.setLineWidth(2)
        
        main_layout = QVBoxLayout(self)
        
        # Title and buttons
        title_layout = QHBoxLayout()
        self.title_label = QLabel(f"<b>{os.path.splitext(filename)[0]}</b>")
        self.title_label.setAlignment(Qt.AlignCenter)
        title_layout.addWidget(self.title_label, alignment=Qt.AlignCenter)
        
        self.view_button = QPushButton("View")
        self.edit_button = QPushButton("Edit Description")
        title_layout.addWidget(self.view_button)
        title_layout.addWidget(self.edit_button)
        
        main_layout.addLayout(title_layout)

        # Description label
        self.description_label = QLabel()
        self.description_label.setWordWrap(True)
        main_layout.addWidget(self.description_label)
        
        self.update_description()
        self.edit_button.clicked.connect(self.edit_description)

    def update_description(self):
        description = self.descriptions_dict.get(self.filename, "No description available.")
        self.description_label.setText(description)

    def edit_description(self):
        current_description = self.descriptions_dict.get(self.filename, "")
        text, ok = QInputDialog.getMultiLineText(self, "Edit Description", "Enter a description:", current_description)
        if ok:
            self.descriptions_dict[self.filename] = text
            self.update_description()
            if self.parent() and hasattr(self.parent(), 'save_descriptions'):
                self.parent().save_descriptions()

# --- Saved Models Page Class ---
class SavedModelsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.descriptions_dict = self.load_descriptions()
        
        self.main_layout = QVBoxLayout(self)
        
        nav_layout = QHBoxLayout()
        self.btn_home = QPushButton("Home")
        self.btn_back_to_viewer = QPushButton("Back to Viewer")
        nav_layout.addWidget(self.btn_home)
        nav_layout.addWidget(self.btn_back_to_viewer)
        self.main_layout.addLayout(nav_layout)
        
        content_layout = QHBoxLayout()
        
        # Left side: Scrollable area for model blocks
        left_frame = QFrame()
        left_frame.setFrameShape(QFrame.StyledPanel)
        left_layout = QVBoxLayout(left_frame)
        self.blocks_layout = QVBoxLayout()
        self.blocks_layout.setAlignment(Qt.AlignTop)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_widget = QWidget()
        scroll_widget.setLayout(self.blocks_layout)
        scroll_area.setWidget(scroll_widget)
        left_layout.addWidget(scroll_area)
        
        self.refresh_button = QPushButton("Refresh List")
        self.refresh_button.clicked.connect(self.refresh_model_blocks)
        left_layout.addWidget(self.refresh_button)
        
        content_layout.addWidget(left_frame, 1)
        
        # Right side: PyVista Viewer
        self.viewer_frame = QFrame()
        self.viewer_frame.setFrameShape(QFrame.StyledPanel)
        self.viewer_layout = QVBoxLayout(self.viewer_frame)
        self.viewer_layout.setContentsMargins(0, 0, 0, 0)
        self.viewer = QtInteractor(self.viewer_frame)
        self.viewer_layout.addWidget(self.viewer.interactor)
        self.viewer.set_background('darkgray')
        self.viewer.show_axes()
        content_layout.addWidget(self.viewer_frame, 3)
        
        self.main_layout.addLayout(content_layout)
        
        self.refresh_model_blocks()

    def load_descriptions(self):
        if not os.path.exists(DESCRIPTIONS_FILE):
            return {}
        try:
            with open(DESCRIPTIONS_FILE, 'r') as f:
                return json.load(f)
        except (IOError, json.JSONDecodeError) as e:
            QMessageBox.warning(self, "Load Error", f"Could not load descriptions file: {e}")
            return {}

    def save_descriptions(self):
        try:
            with open(DESCRIPTIONS_FILE, 'w') as f:
                json.dump(self.descriptions_dict, f, indent=4)
        except IOError as e:
            QMessageBox.critical(self, "Save Error", f"Could not save descriptions file: {e}")

    def clear_blocks(self):
        while self.blocks_layout.count():
            item = self.blocks_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def refresh_model_blocks(self):
        self.clear_blocks()
        if not os.path.exists(SAVED_MODELS_FOLDER):
            os.makedirs(SAVED_MODELS_FOLDER)
        
        for file in os.listdir(SAVED_MODELS_FOLDER):
            if file.endswith('.glb'):
                model_widget = SavedModelWidget(file, self.descriptions_dict, self)
                model_widget.view_button.clicked.connect(lambda _, f=file: self.display_model(f))
                self.blocks_layout.addWidget(model_widget)
        
        self.blocks_layout.addStretch()

    def display_model(self, filename):
        file_path = os.path.join(SAVED_MODELS_FOLDER, filename)
        self.load_model(file_path)

    def load_model(self, model_path):
        self.viewer.clear()
        try:
            tm_scene = trimesh.load(model_path, force='scene')
            if tm_scene is None:
                QMessageBox.critical(self, "Load Error", "Failed to load the model.")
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
        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"An error occurred loading the model:\n{e}")
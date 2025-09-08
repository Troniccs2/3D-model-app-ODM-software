import os
import io
import pyvista as pv
import trimesh
from pyvistaqt import QtInteractor
import numpy as np

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QListWidget, QListWidgetItem, QMessageBox
)
from PyQt5.QtCore import Qt, pyqtSignal

class SavedModelsPage(QWidget):
    goto_home_signal = pyqtSignal()
    
    def __init__(self, parent=None, db_manager=None, user_id=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.user_id = user_id
        
        main_layout = QHBoxLayout(self)

        # Left side: List and controls
        list_control_layout = QVBoxLayout()
        list_control_layout.setAlignment(Qt.AlignTop)

        nav_layout = QHBoxLayout()
        self.btn_home = QPushButton("Home")
        self.btn_home.clicked.connect(self.goto_home_signal.emit)
        nav_layout.addWidget(self.btn_home)
        list_control_layout.addLayout(nav_layout)
        
        self.header_label = QLabel("Your Saved 3D Models")
        list_control_layout.addWidget(self.header_label)

        self.model_list_widget = QListWidget()
        list_control_layout.addWidget(self.model_list_widget)

        self.load_button = QPushButton("Load Selected Model")
        self.load_button.setEnabled(False)
        list_control_layout.addWidget(self.load_button)
        
        main_layout.addLayout(list_control_layout)
        
        # Right side: The 3D viewer
        self.viewer = QtInteractor(self)
        self.viewer.set_background('darkgray')
        self.viewer.show_axes()
        main_layout.addWidget(self.viewer.interactor)
        
        self.model_list_widget.itemSelectionChanged.connect(self.update_load_button_state)
        self.load_button.clicked.connect(self.load_selected_model)
        
    def showEvent(self, event):
        super().showEvent(event)
        self.populate_model_list()

    def populate_model_list(self):
        self.model_list_widget.clear()
        if not self.db_manager or not self.user_id:
            QMessageBox.critical(self, "Error", "Database connection or user ID is not available.")
            return

        models = self.db_manager.get_user_glb_files(self.user_id)
        if models:
            for model_id, model_name, creation_date in models:
                item = QListWidgetItem(f"{model_name} (Created: {creation_date})")
                item.setData(Qt.UserRole, model_id)
                self.model_list_widget.addItem(item)
        else:
            self.model_list_widget.addItem("No saved models found.")
            self.load_button.setEnabled(False)

    def update_load_button_state(self):
        selected_item = self.model_list_widget.currentItem()
        is_valid_item = selected_item and selected_item.data(Qt.UserRole) is not None
        self.load_button.setEnabled(is_valid_item)

    def load_selected_model(self):
        selected_item = self.model_list_widget.currentItem()
        if selected_item:
            model_id = selected_item.data(Qt.UserRole)
            model_data = self.db_manager.get_glb_file_data(model_id)
            if model_data:
                self.display_model(model_data)
            else:
                QMessageBox.critical(self, "Error", "Failed to retrieve model data.")

    def display_model(self, model_data):
        self.viewer.clear()
        try:
            model_stream = io.BytesIO(model_data)
            tm_scene = trimesh.load(file_obj=model_stream, file_type='glb', force='scene')
            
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
            QMessageBox.critical(self, "Display Error", f"Failed to load and display model.\nError: {e}")
            self.viewer.clear()
            self.viewer.show()
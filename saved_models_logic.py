import os
import trimesh
import pyvista as pv
from pyvistaqt import QtInteractor
import numpy as np
import shutil
import json
import random

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QInputDialog, QFrame,
    QScrollArea, QMessageBox, QSizePolicy, QGridLayout
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QPixmap

# --- Configuration ---
SAVED_MODELS_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved_models")
THUMBNAILS_FOLDER = os.path.join(SAVED_MODELS_FOLDER, "thumbnails")
DESCRIPTIONS_FILE = os.path.join(SAVED_MODELS_FOLDER, "descriptions.json")
BACKGROUND_IMAGES_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "background_images")

# --- Custom Widget for Saved Models ---
class SavedModelWidget(QFrame):
    
    view_requested = pyqtSignal(str)
    
    def __init__(self, filename, background_image_path, descriptions_dict, parent=None):
        super().__init__(parent)
        self.filename = filename
        self.descriptions_dict = descriptions_dict
        self.is_expanded = False
        
        qt_background_path = background_image_path.replace(os.sep, '/')

        self.setFixedSize(200, 150)

        style_sheet = f"""
            QFrame#SavedModelBlock {{
                border-image: url("{qt_background_path}") 1;
                border: 1px solid #d0d0d0;
                border-radius: 10px;
                padding: 0px;
            }}
            QLabel#ModelTitle {{
                color: white;
                background-color: rgba(0, 0, 0, 100);
                padding: 2px 5px;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
            }}
            QLabel#DescriptionText {{
                color: white;
                background-color: rgba(0, 0, 0, 100);
                padding: 2px 5px;
                border-bottom-left-radius: 10px;
                border-bottom-right-radius: 10px;
            }}
            QPushButton {{
                background-color: rgba(70, 130, 180, 200);
                color: white;
                border-radius: 5px;
                padding: 5px;
            }}
            QPushButton:hover {{
                background-color: rgba(100, 160, 200, 220);
            }}
        """
        self.setObjectName("SavedModelBlock")
        self.setStyleSheet(style_sheet)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        self.title_label = QLabel(f"<b>{os.path.splitext(self.filename)[0]}</b>")
        self.title_label.setObjectName("ModelTitle")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.title_label.setMinimumHeight(30)
        main_layout.addWidget(self.title_label)
        
        main_layout.addStretch()
        
        self.collapsible_widget = QWidget()
        self.collapsible_widget.hide()
        self.collapsible_layout = QVBoxLayout(self.collapsible_widget)
        self.collapsible_layout.setContentsMargins(0, 0, 0, 0)

        buttons_layout = QHBoxLayout()
        self.view_button = QPushButton("View")
        self.edit_button = QPushButton("Description")
        
        buttons_layout.addWidget(self.view_button)
        buttons_layout.addWidget(self.edit_button)

        self.description_label = QLabel()
        self.description_label.setObjectName("DescriptionText")
        self.description_label.setWordWrap(True)
        self.description_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.description_label.setMinimumHeight(40)
        
        self.collapsible_layout.addLayout(buttons_layout)
        self.collapsible_layout.addWidget(self.description_label)
        
        main_layout.addWidget(self.collapsible_widget)

        self.update_description()
        
        self.view_button.clicked.connect(lambda: self.view_requested.emit(self.filename))
        self.edit_button.clicked.connect(self.edit_description)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.toggle_collapse()
        super().mousePressEvent(event)
        
    def toggle_collapse(self):
        self.is_expanded = not self.is_expanded
        self.collapsible_widget.setVisible(self.is_expanded)
        if self.is_expanded:
            self.setFixedSize(200, 250)
        else:
            self.setFixedSize(200, 150)
        if self.parent() and self.parent().parent():
            self.parent().parent().updateGeometry()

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
        
        if not os.path.exists(BACKGROUND_IMAGES_FOLDER):
            os.makedirs(BACKGROUND_IMAGES_FOLDER)
            
        self.descriptions_dict = self.load_descriptions()
        
        self.main_layout = QVBoxLayout(self)
        
        nav_layout = QHBoxLayout()
        self.btn_home = QPushButton("Home")
        nav_layout.addWidget(self.btn_home)
        self.main_layout.addLayout(nav_layout)
        
        content_layout = QHBoxLayout()
        
        self.blocks_frame = QFrame()
        self.blocks_frame.setFrameShape(QFrame.StyledPanel)
        blocks_layout_container = QVBoxLayout(self.blocks_frame)
        
        self.blocks_grid_layout = QGridLayout()
        self.blocks_grid_layout.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.blocks_grid_layout.setSpacing(10)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_content_widget = QWidget()
        scroll_content_widget.setLayout(self.blocks_grid_layout)
        scroll_area.setWidget(scroll_content_widget)
        blocks_layout_container.addWidget(scroll_area)
        
        self.refresh_button = QPushButton("Refresh List")
        self.refresh_button.clicked.connect(self.refresh_model_blocks)
        blocks_layout_container.addWidget(self.refresh_button)
        
        content_layout.addWidget(self.blocks_frame, 1)
        
        self.viewer_frame = QFrame()
        self.viewer_frame.setFrameShape(QFrame.StyledPanel)
        self.viewer_layout = QVBoxLayout(self.viewer_frame)
        self.viewer_layout.setContentsMargins(0, 0, 0, 0)
        # Note: self.viewer is initialized inside display_model now.
        
        self.btn_back_to_blocks = QPushButton("Back to Saved Models")
        self.btn_back_to_blocks.clicked.connect(self.show_blocks)
        self.viewer_layout.addWidget(self.btn_back_to_blocks)
        
        self.viewer_frame.hide()
        
        content_layout.addWidget(self.viewer_frame, 3)
        
        self.main_layout.addLayout(content_layout)
        
        # Initial population of model blocks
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
        while self.blocks_grid_layout.count():
            item = self.blocks_grid_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def refresh_model_blocks(self):
        self.clear_blocks()
        if not os.path.exists(SAVED_MODELS_FOLDER):
            os.makedirs(SAVED_MODELS_FOLDER)
        
        background_images = [os.path.join(BACKGROUND_IMAGES_FOLDER, f) for f in os.listdir(BACKGROUND_IMAGES_FOLDER) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]

        if not background_images:
             QMessageBox.information(self, "Info", "No background images found. Please add some images to the 'background_images' folder.")
             return

        row, col = 0, 0
        for file in os.listdir(SAVED_MODELS_FOLDER):
            if file.endswith('.glb'):
                model_path = os.path.join(SAVED_MODELS_FOLDER, file)
                
                random_background = random.choice(background_images)
                
                model_widget = SavedModelWidget(file, random_background, self.descriptions_dict, self)
                model_widget.view_requested.connect(self.display_model)
                self.blocks_grid_layout.addWidget(model_widget, row, col)
                
                col += 1
                if col > 2:
                    col = 0
                    row += 1
        
        self.blocks_grid_layout.setRowStretch(row, 1)

    def show_blocks(self):
        """Hides the viewer frame and shows the model blocks frame."""
        self.viewer_frame.hide()
        self.blocks_frame.show()
        
        if hasattr(self, 'viewer') and self.viewer is not None:
            self.viewer.close()
            self.viewer_layout.removeWidget(self.viewer.interactor)
            self.viewer = None

    def display_model(self, filename):
        file_path = os.path.join(SAVED_MODELS_FOLDER, filename)
        self.blocks_frame.hide()
        self.viewer_frame.show()
        
        self.viewer = QtInteractor(self.viewer_frame)
        self.viewer.set_background('darkgray')
        self.viewer.show_axes()
        self.viewer_layout.insertWidget(0, self.viewer.interactor)
        
        self.load_model(file_path)

    def load_model(self, model_path):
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
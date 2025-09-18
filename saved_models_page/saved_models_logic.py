# saved_models_page/saved_models_logic.py
import io
import pyvista as pv
import trimesh
import numpy as np
import os
from pyvistaqt import QtInteractor

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QMessageBox, QFileDialog
from PyQt5.QtCore import Qt, QDateTime, QCoreApplication

# Import the new tile-based UI component
from .saved_models_ui import SavedModelsUI 

class SavedModelsPage(QWidget):
    """
    Controller/Logic class. It integrates the UI, the PyVista Viewer, and DB logic.
    Handles data retrieval, model display, and tile interaction logic.
    """
    
    def __init__(self, parent=None, db_manager=None, user_id=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.user_id = user_id
        self.current_models = [] # Cache for (model_id, name, date) list

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 1. Left Side: The UI Component (Tile Design)
        self.ui = SavedModelsUI()
        main_layout.addWidget(self.ui, stretch=1)
        
        # 2. Right Side: The 3D viewer (PyVista)
        self.viewer = QtInteractor(self)
        # 🎯 CRITICAL FIX: Changed the background color from '#151525' (dark blue/purple) to 'black'
        self.viewer.set_background('black') 
        self.viewer.show_axes()
        main_layout.addWidget(self.viewer.interactor, stretch=3)
        
        # 3. Connect UI Signals to Logic Methods
        self.ui.refresh_button_clicked.connect(self.populate_model_list)
        
        self.ui.tile_view_clicked.connect(self.load_selected_model_logic)
        self.ui.tile_description_clicked.connect(self.show_description)
        self.ui.tile_export_clicked.connect(self.export_model_logic)
        self.ui.tile_delete_clicked.connect(self.delete_model_logic)
        
        # Initial population
        self.populate_model_list()

    def showEvent(self, event):
        """Ensure the list is refreshed every time the page becomes visible."""
        super().showEvent(event)
        self.populate_model_list()

    # --- Helper Methods ---

    def get_model_info_by_id(self, model_id: int):
        """Helper to retrieve cached model name and date info by ID."""
        # Ensure user_id is an integer when retrieving from the cache list
        model_id = int(model_id) if isinstance(model_id, (str, float)) else model_id
        for mid, name, date in self.current_models:
            if mid == model_id:
                return name, date
        return None, None

    # --- Core Logic Methods ---

    def populate_model_list(self):
        """
        Fetches model data from the DB, caches it, and calls the UI to draw tiles.
        Uses the date string directly from the DB.
        """
        self.viewer.clear()
        self.viewer.show()
        
        if not self.db_manager or not self.user_id:
            QMessageBox.critical(self, "Error", "Database connection or user ID is not available.")
            self.ui.populate_tiles([])
            return

        try:
            # Safely cast user_id to int just before the DB call for robustness
            user_id_int = int(self.user_id) if self.user_id is not None else -1
            
            # Assumes get_user_glb_files returns list of (model_id, model_name, creation_date_str)
            models = self.db_manager.get_user_glb_files(user_id_int)
            
            self.current_models = [] 
            
            for model_id, model_name, creation_date_str in models:
                # FIX: Use the date string directly since DBManager returns TEXT.
                # Avoids QDateTime.fromSecsSinceEpoch() which caused the previous error.
                date_str = creation_date_str
                
                self.current_models.append((model_id, model_name, date_str))
            
            self.ui.populate_tiles(self.current_models)
            print(f"DEBUG: Successfully loaded {len(models)} models.")

        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Failed to load models: {e}")
            self.ui.populate_tiles([])


    def load_selected_model_logic(self, model_id: int):
        """Handles the 'View' button click by loading the model data."""
        model_name, _ = self.get_model_info_by_id(model_id)
        
        try:
            model_data = self.db_manager.get_glb_file_data(model_id)
            
            if model_data is None:
                QMessageBox.critical(self, "Error", "Failed to retrieve model data (Database returned no data).")
                print(f"ERROR: DBManager returned None for model ID {model_id}.")
                return
            
            QMessageBox.information(self, "Loading Model", f"Displaying model: {model_name}")
            self.display_model(model_data)

        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Database error retrieving model: {e}")


    def delete_model_logic(self, model_id: int):
        """Handles the 'Delete' button click and updates the list."""
        model_name, _ = self.get_model_info_by_id(model_id)

        reply = QMessageBox.question(self, 'Confirm Delete',
            f"Are you sure you want to permanently delete the model: {model_name}?", 
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            try:
                self.db_manager.delete_glb_file(model_id) 
                self.populate_model_list()
                QMessageBox.information(self, "Deleted", f"Model {model_name} deleted.")
            except Exception as e:
                QMessageBox.critical(self, "Delete Error", f"Failed to delete model: {e}")

    def show_description(self, model_id: int):
        """Shows model description/details."""
        model_name, date_info = self.get_model_info_by_id(model_id)
        QMessageBox.information(self, "Model Details", 
            f"Model: {model_name}\nCreated: {date_info}\n\n[Display details retrieved from the database, e.g., model metadata, user notes.]")

    def export_model_logic(self, model_id: int):
        """Handles exporting model data to a local file."""
        model_name, _ = self.get_model_info_by_id(model_id)
        
        try:
            model_data = self.db_manager.get_glb_file_data(model_id)
            if not model_data:
                QMessageBox.critical(self, "Export Error", "Failed to retrieve model data for export.")
                return
        except Exception as e:
            QMessageBox.critical(self, "Export Error", f"DB error retrieving data: {e}")
            return
            
        default_name = model_name.split(' (')[0].replace(' ', '_')
        file_path, _ = QFileDialog.getSaveFileName(self, "Export Model", default_name, "GLB File (*.glb)")
        
        if file_path:
            try:
                with open(file_path, 'wb') as f:
                    f.write(model_data)
                QMessageBox.information(self, "Export Successful", f"Model exported successfully to:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Failed", f"Failed to write file:\n{e}")
                
    def display_model(self, model_data: bytes):
        """Displays the GLB data byte stream in the PyVista viewer."""
        self.viewer.clear()
        try:
            model_stream = io.BytesIO(model_data)
            tm_scene = trimesh.load(file_obj=model_stream, file_type='glb', force='scene')
            
            if not tm_scene.geometry:
                 raise ValueError("GLB data loaded but contains no mesh geometry.")
            
            self.viewer.reset_camera()
            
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
            QMessageBox.critical(self, "Display Error", 
                                 f"Failed to load and display model (Processing Error).\n\nDetails: {e}")
            print(f"TRIMESH/PYVISTA CRITICAL ERROR: {e}")
            self.viewer.clear()
            self.viewer.show()
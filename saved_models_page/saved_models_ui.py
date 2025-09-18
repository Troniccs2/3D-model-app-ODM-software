from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QGridLayout, QPushButton,
    QHBoxLayout, QFrame, QScrollArea, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QPixmap
import os 
import random # <--- NEW: Import random for shuffling

# --- Theme Colors ---
THEME_BG_COLOR_HEX = "#2c3e50" 
VIEWER_BG_COLOR_HEX = "#000000"
TILE_BG_COLOR_HEX = "#34495e"
ACCENT_COLOR_HEX = "#3498db"

# ----------------------------------------------------------------------
# --- NEW: List of available thumbnail filenames (UPDATED WITH YOUR NAMES) ---
# IMPORTANT: Ensure these files exist in saved_models_page/images/
AVAILABLE_THUMBNAILS = [
    "buddycar.png", 
    "buddygreen.png", 
    "purplecar.png", 
    "redcar.png", 
    "yellowcar.png", 
]
# ----------------------------------------------------------------------

# ----------------------------------------------------------------------
## 1. Custom Widget for each Model Block (Tile)
# (Class remains unchanged)
# ----------------------------------------------------------------------
class ModelTile(QFrame):
    """
    A single block/container representing a saved 3D model.
    """
    view_clicked = pyqtSignal(int)
    description_clicked = pyqtSignal(int)
    export_clicked = pyqtSignal(int)
    delete_clicked = pyqtSignal(int)

    def __init__(self, model_id: int, model_name: str, date_info: str, thumbnail_path=None, parent=None):
        super().__init__(parent)
        self.model_id = model_id
        self.thumbnail_path = thumbnail_path 
        
        # Tile Styling (Unchanged)
        self.setFrameShape(QFrame.StyledPanel)
        self.setFixedSize(220, 180) 
        self.setStyleSheet(f"""
            ModelTile {{
                background-color: {TILE_BG_COLOR_HEX};
                border: 1px solid {THEME_BG_COLOR_HEX};
                border-radius: 8px;
                padding: 10px;
            }}
            ModelTile:hover {{
                border: 1px solid {ACCENT_COLOR_HEX};
            }}
            QLabel {{ 
                font-size: 14px; 
                font-weight: bold; 
                color: #ecf0f1;
            }}
            QPushButton {{
                background-color: #5d6d7e; 
                color: #ecf0f1;
                border: none;
                padding: 6px 0px;
                border-radius: 4px;
                font-size: 11px;
                font-weight: normal;
            }}
            QPushButton:hover {{
                background-color: {ACCENT_COLOR_HEX};
                color: white;
            }}
            #DeleteButton {{
                background-color: #c0392b;
                color: white;
            }}
            #DeleteButton:hover {{
                background-color: #e74c3c;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(5, 5, 5, 5)

        # Title Label
        title_label = QLabel(model_name)
        title_label.setToolTip(f"Created: {date_info}")
        title_label.setWordWrap(True)
        title_label.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(title_label)
        
        # Placeholder for 3D Thumbnail 
        thumbnail_placeholder = QFrame()
        thumbnail_placeholder.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        
        placeholder_layout = QVBoxLayout(thumbnail_placeholder)
        placeholder_layout.setContentsMargins(0,0,0,0)
        
        # --- IMAGE DISPLAY LOGIC: Simple If/Else for Image or Blank ---
        if self.thumbnail_path and os.path.exists(self.thumbnail_path):
            # 1. Display the specific image (PNG Logic)
            thumbnail_placeholder.setStyleSheet(f"background-color: transparent; border-radius: 5px;") 
            
            image_label = QLabel()
            image_label.setAlignment(Qt.AlignCenter)
            
            pixmap = QPixmap(self.thumbnail_path)
            
            # Scale the image to fit nicely within the thumbnail frame
            scaled_pixmap = pixmap.scaled(
                200, 100, 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )
            image_label.setPixmap(scaled_pixmap)
            placeholder_layout.addWidget(image_label)
            
        else:
            # 2. Fallback to a BLANK black box
            thumbnail_placeholder.setStyleSheet(f"""
                QFrame {{
                    background-color: {VIEWER_BG_COLOR_HEX}; 
                    border: 1px solid #444444; 
                    border-radius: 5px;
                }}
            """) 
            
            # Add a small centered text indicating 'No Preview'
            placeholder_label = QLabel("No Preview Available")
            placeholder_label.setAlignment(Qt.AlignCenter)
            placeholder_label.setStyleSheet("color: #666666; font-size: 11px; background: transparent;")
            placeholder_layout.addWidget(placeholder_label)


        layout.addWidget(thumbnail_placeholder, stretch=1)
        
        # Button Layouts (Unchanged)
        btn_layout_1 = QHBoxLayout()
        btn_layout_1.setSpacing(5)
        
        self.btn_view = QPushButton("👁 View")
        self.btn_desc = QPushButton("i Details")
        self.btn_export = QPushButton("⤓ Export")

        btn_layout_2 = QHBoxLayout()
        btn_layout_2.setSpacing(5)
        self.btn_delete = QPushButton("🗑 Delete")
        self.btn_delete.setObjectName("DeleteButton")
        
        # Connect button clicks to emit signals with the model ID
        self.btn_view.clicked.connect(lambda: self.view_clicked.emit(self.model_id))
        self.btn_desc.clicked.connect(lambda: self.description_clicked.emit(self.model_id))
        self.btn_export.clicked.connect(lambda: self.export_clicked.emit(self.model_id))
        self.btn_delete.clicked.connect(lambda: self.delete_clicked.emit(self.model_id))
        
        # Add buttons to layouts
        for btn in (self.btn_view, self.btn_desc, self.btn_export):
            btn_layout_1.addWidget(btn)
        
        btn_layout_2.addStretch(1)
        btn_layout_2.addWidget(self.btn_delete)

        layout.addLayout(btn_layout_1)
        layout.addLayout(btn_layout_2)


# ----------------------------------------------------------------------
## 2. Main UI Container (The Page Layout)
# ----------------------------------------------------------------------
class SavedModelsUI(QWidget):
    
    tile_view_clicked = pyqtSignal(int)
    tile_description_clicked = pyqtSignal(int)
    tile_export_clicked = pyqtSignal(int)
    tile_delete_clicked = pyqtSignal(int)
    
    refresh_button_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setStyleSheet(self._get_base_stylesheet())
        self.current_model_data = [] 

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --- Header ---
        header_widget = QFrame()
        header_widget.setFrameShape(QFrame.StyledPanel)
        header_widget.setStyleSheet(f"background-color: {TILE_BG_COLOR_HEX}; padding: 10px; border: none;")
        header_layout = QHBoxLayout(header_widget)
        header_layout.setAlignment(Qt.AlignLeft)
        header_layout.setContentsMargins(20, 10, 20, 10)
        
        title = QLabel("📂 Saved 3D Models")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet(f"color: #3498db;")
        header_layout.addWidget(title)
        
        header_layout.addStretch(1)
        
        self.btn_refresh = QPushButton("🔄 Refresh List")
        self.btn_refresh.setFixedWidth(150)
        self.btn_refresh.setStyleSheet(f"""
            QPushButton {{
                background-color: {ACCENT_COLOR_HEX};
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 15px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #5dade2;
            }}
        """)
        self.btn_refresh.clicked.connect(self.refresh_button_clicked.emit)
        header_layout.addWidget(self.btn_refresh)
        
        main_layout.addWidget(header_widget)

        # --- Scrollable Grid Area (The Tile Holder) ---
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setStyleSheet(f"border: none; background-color: {THEME_BG_COLOR_HEX};")

        self.tile_container = QWidget()
        self.tile_container.setStyleSheet("background-color: transparent;")
        self.grid_layout = QGridLayout(self.tile_container)
        self.grid_layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.grid_layout.setSpacing(20)
        self.grid_layout.setContentsMargins(20, 20, 20, 20)
        
        self.scroll_area.setWidget(self.tile_container)
        main_layout.addWidget(self.scroll_area)
        
        self.empty_label = QLabel("No saved models found. Start creating new ones!")
        self.empty_label.setAlignment(Qt.AlignCenter)
        self.empty_label.setStyleSheet("color: #bdc3c7; font-size: 18px; margin-top: 50px;")
        
        self.grid_layout.addWidget(self.empty_label, 0, 0, 1, -1, Qt.AlignCenter)
        self.empty_label.hide()


    def _get_base_stylesheet(self):
        """Returns the base stylesheet for the page, matching GLBViewerApp."""
        return f"""
            QWidget {{
                background-color: {THEME_BG_COLOR_HEX};
                color: #ecf0f1;
                font-family: Arial;
            }}
            QScrollBar:vertical {{
                border: 1px solid #34495e;
                background: {THEME_BG_COLOR_HEX};
                width: 10px;
                margin: 0px 0px 0px 0px;
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical {{
                background: {ACCENT_COLOR_HEX};
                min-height: 20px;
                border-radius: 5px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background: none;
            }}
        """

    def populate_tiles(self, models_data):
        """
        Clears the current grid and fills it with new ModelTiles.
        Assigns unique, randomly selected thumbnails to models if available.
        """
        self.current_model_data = models_data 
        
        # --- Cleanup Logic (Unchanged) ---
        items_to_remove = []
        for i in reversed(range(self.grid_layout.count())): 
            item = self.grid_layout.itemAt(i)
            if item is None: continue
            
            widget = item.widget()
            if widget is self.empty_label: continue 

            items_to_remove.append(item)
            
        for item in items_to_remove:
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
            self.grid_layout.removeItem(item)

        if not models_data:
            if self.grid_layout.indexOf(self.empty_label) == -1:
                self.grid_layout.addWidget(self.empty_label, 0, 0, 1, -1, Qt.AlignCenter)
            self.empty_label.show()
            return
        
        self.empty_label.hide()
        
        # Layout calculation
        scroll_area_width = self.scroll_area.viewport().width()
        cols = max(1, scroll_area_width // 240) 

        # --- PATH CALCULATION FOR PNG ---
        current_dir = os.path.dirname(os.path.abspath(__file__))
        base_images_folder = os.path.join(current_dir, "images")
        
        # Create a *copy* of the available thumbnails list and shuffle it
        shuffled_thumbnails = list(AVAILABLE_THUMBNAILS)
        random.shuffle(shuffled_thumbnails) # <--- NEW: Shuffles the list
        
        num_thumbnails = len(shuffled_thumbnails)
        # --- END PATH CALCULATION ---

        row, col = 0, 0
        for index, (model_id, name, date_info) in enumerate(models_data): 
            
            thumbnail_path = None
            
            # --- UPDATED ASSIGNMENT LOGIC (Random, Non-Repeating) ---
            # Only assign a thumbnail if the model index is less than the number of available images.
            if index < num_thumbnails:
                # Use the shuffled list to get a unique, random thumbnail
                thumbnail_filename = shuffled_thumbnails[index] 
                thumbnail_path = os.path.join(base_images_folder, thumbnail_filename)
                
                # Check if the file actually exists before passing the path
                if not os.path.exists(thumbnail_path):
                    # If the selected file doesn't exist, set path to None, which shows the blank box
                    print(f"Warning: Thumbnail file not found: {thumbnail_path}") # <--- Helpful for debugging
                    thumbnail_path = None
            
            # If index >= num_thumbnails, thumbnail_path remains None, showing the blank box.
            # --- END UPDATED ASSIGNMENT LOGIC ---

            # Pass the thumbnail_path to the ModelTile constructor
            tile = ModelTile(model_id, name, date_info, thumbnail_path, self.tile_container)
            
            tile.view_clicked.connect(self.tile_view_clicked.emit)
            tile.description_clicked.connect(self.tile_description_clicked.emit)
            tile.export_clicked.connect(self.tile_export_clicked.emit)
            tile.delete_clicked.connect(self.tile_delete_clicked.emit)
            
            self.grid_layout.addWidget(tile, row, col)
            
            col += 1
            if col >= cols:
                col = 0
                row += 1
                
        if col != 0:
            self.grid_layout.setColumnStretch(col, 1)


    def resizeEvent(self, event):
        """Recalculate the grid layout when the scroll area width changes."""
        super().resizeEvent(event)
        
        if self.current_model_data:
             self.populate_tiles(self.current_model_data)
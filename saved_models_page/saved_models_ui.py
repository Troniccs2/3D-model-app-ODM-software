# saved_models_page/saved_models_ui.py

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QGridLayout, QPushButton,
    QHBoxLayout, QFrame, QScrollArea, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QPixmap
import os
import random

# --- Theme Colors (kept for accents) ---
THEME_BG_COLOR_HEX = "#2c3e50"     
VIEWER_BG_COLOR_HEX = "#000000"
TILE_BG_COLOR_HEX = "#34495e"
ACCENT_COLOR_HEX = "#3498db"


# --- List of available thumbnail filenames ---
# IMPORTANT: Ensure these files exist in saved_models_page/images/
AVAILABLE_THUMBNAILS = [
    "buddycar.png",
    "buddygreen.png",
    "purplecar.png",
    "redcar.png",
    "yellowcar.png",
]




# Custom Widget for each Model Block (Tile)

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

        self.setFrameShape(QFrame.StyledPanel)
        self.setFixedSize(220, 180)

        # Background change: tile uses translucent panel so global bg shows through
        self.setStyleSheet(f"""
            ModelTile {{
                background-color: rgba(0, 0, 0, 0.40);
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 8px;
                padding: 10px;
            }}
            ModelTile:hover {{
                border: 1px solid {ACCENT_COLOR_HEX};
            }}
            QLabel {{
                background: transparent;
                font-size: 14px;
                font-weight: bold;
                color: #ecf0f1;
            }}
            #ViewButton, #DetailsButton, #ExportButton, #DeleteButton {{
                border: none;
                padding: 6px 0px;
                border-radius: 4px;
                font-size: 11px;
                font-weight: normal;
                min-height: 25px;
            }}
            #ViewButton {{
                background-color: #27ae60;  /* Professional Green */
                color: white;
            }}
            #DetailsButton {{
                background-color: #e67e22;  /* Professional Orange */
                color: white;
            }}
            #ExportButton {{
                background-color: #3498db;  /* Professional Blue */
                color: white;
            }}
            #DeleteButton {{
                background-color: #c0392b;  /* Professional Red */
                color: white;
            }}
            #ViewButton:hover {{ background-color: #2ecc71; }}
            #DetailsButton:hover {{ background-color: #d35400; }}
            #ExportButton:hover {{ background-color: #2980b9; }}
            #DeleteButton:hover {{ background-color: #e74c3c; }}
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(5, 5, 5, 5)

        title_label = QLabel(model_name)
        title_label.setToolTip(f"Created: {date_info}")
        title_label.setWordWrap(True)
        title_label.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(title_label)

        thumbnail_placeholder = QFrame()
        thumbnail_placeholder.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)

        placeholder_layout = QVBoxLayout(thumbnail_placeholder)
        placeholder_layout.setContentsMargins(0, 0, 0, 0)

        if self.thumbnail_path and os.path.exists(self.thumbnail_path):
            thumbnail_placeholder.setStyleSheet("background-color: transparent; border-radius: 5px;")

            image_label = QLabel()
            image_label.setAlignment(Qt.AlignCenter)

            pixmap = QPixmap(self.thumbnail_path)
            scaled_pixmap = pixmap.scaled(200, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            image_label.setPixmap(scaled_pixmap)
            placeholder_layout.addWidget(image_label)

        else:
            # Use a dark, very slightly translucent viewer area
            thumbnail_placeholder.setStyleSheet("""
                QFrame {
                    background-color: rgba(0,0,0,0.55);
                    border: 1px solid rgba(255,255,255,0.15);
                    border-radius: 5px;
                }
            """)
            placeholder_label = QLabel("No Preview Available")
            placeholder_label.setAlignment(Qt.AlignCenter)
            placeholder_label.setStyleSheet("color: #9aa4ad; font-size: 11px; background: transparent;")
            placeholder_layout.addWidget(placeholder_label)

        layout.addWidget(thumbnail_placeholder, stretch=1)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(5)

        self.btn_view = QPushButton("View")
        self.btn_view.setObjectName("ViewButton")

        # 'Description' button id kept as 'DetailsButton' to match stylesheet above
        self.btn_desc = QPushButton("Description")
        self.btn_desc.setObjectName("DetailsButton")

        self.btn_export = QPushButton("Export")
        self.btn_export.setObjectName("ExportButton")

        self.btn_delete = QPushButton("Delete")
        self.btn_delete.setObjectName("DeleteButton")

        self.btn_view.clicked.connect(lambda: self.view_clicked.emit(self.model_id))
        self.btn_desc.clicked.connect(lambda: self.description_clicked.emit(self.model_id))
        self.btn_export.clicked.connect(lambda: self.export_clicked.emit(self.model_id))
        self.btn_delete.clicked.connect(lambda: self.delete_clicked.emit(self.model_id))

        btn_layout.addWidget(self.btn_view)
        btn_layout.addWidget(self.btn_desc)
        btn_layout.addWidget(self.btn_export)
        btn_layout.addWidget(self.btn_delete)

        layout.addLayout(btn_layout)



# Main UI Container (The Page Layout)

class SavedModelsUI(QWidget):

    tile_view_clicked = pyqtSignal(int)
    tile_description_clicked = pyqtSignal(int)
    tile_export_clicked = pyqtSignal(int)
    tile_delete_clicked = pyqtSignal(int)

    refresh_button_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        # Page is transparent—MainWindow provides the global background image
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent; color: #ecf0f1; font-family: Arial;")
        self.current_model_data = []

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 12, 16, 16)
        main_layout.setSpacing(12)

        # --- Header (translucent bar) ---
        header_widget = QFrame()
        header_widget.setFrameShape(QFrame.StyledPanel)
        header_widget.setStyleSheet("""
            QFrame {
                background-color: rgba(0,0,0,0.38);
                border: 1px solid rgba(255,255,255,0.10);
                border-radius: 10px;
                padding: 10px;
            }
            QLabel { background: transparent; }
        """)
        header_layout = QHBoxLayout(header_widget)
        header_layout.setAlignment(Qt.AlignLeft)
        header_layout.setContentsMargins(20, 10, 20, 10)

        title = QLabel("Saved 3D Models")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet(f"color: {ACCENT_COLOR_HEX};")
        header_layout.addWidget(title)

        header_layout.addStretch(1)

        self.btn_refresh = QPushButton("Refresh List")
        self.btn_refresh.setFixedWidth(150)
        self.btn_refresh.setStyleSheet(f"""
            QPushButton {{
                background-color: {ACCENT_COLOR_HEX};
                color: white;
                border: none;
                border-radius: 8px;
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

        # --- Scrollable Grid Area (transparent viewport) ---
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        # Make the scroll area and its viewport transparent
        self.scroll_area.setStyleSheet("border: none; background: transparent;")
        self.scroll_area.viewport().setStyleSheet("background: transparent;")
        self.scroll_area.setAttribute(Qt.WA_StyledBackground, True)
        self.scroll_area.viewport().setAttribute(Qt.WA_StyledBackground, True)

        self.tile_container = QWidget()
        self.tile_container.setAttribute(Qt.WA_StyledBackground, True)
        self.tile_container.setStyleSheet("background: transparent;")
        self.grid_layout = QGridLayout(self.tile_container)
        self.grid_layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.grid_layout.setSpacing(20)
        self.grid_layout.setContentsMargins(20, 20, 20, 20)

        self.scroll_area.setWidget(self.tile_container)
        main_layout.addWidget(self.scroll_area)

        self.empty_label = QLabel("No saved models found. Start creating new ones!")
        self.empty_label.setAlignment(Qt.AlignCenter)
        self.empty_label.setStyleSheet("color: #bdc3c7; font-size: 18px; background: transparent; margin-top: 50px;")

        self.grid_layout.addWidget(self.empty_label, 0, 0, 1, -1, Qt.AlignCenter)
        self.empty_label.hide()

    def _get_base_stylesheet(self):
        """
        (Kept for compatibility; not used as the page's base bg anymore.)
        Maintains scrollbar styling to match the rest of the app.
        """
        return f"""
            QScrollBar:vertical {{
                border: 1px solid rgba(255,255,255,0.10);
                background: transparent;
                width: 10px;
                margin: 0;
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

        # --- Cleanup Logic ---
        items_to_remove = []
        for i in reversed(range(self.grid_layout.count())):
            item = self.grid_layout.itemAt(i)
            if item is None:
                continue

            widget = item.widget()
            if widget is self.empty_label:
                continue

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

        shuffled_thumbnails = list(AVAILABLE_THUMBNAILS)
        random.shuffle(shuffled_thumbnails)

        num_thumbnails = len(shuffled_thumbnails)
        # --- END PATH CALCULATION ---

        row, col = 0, 0
        for index, (model_id, name, date_info) in enumerate(models_data):

            thumbnail_path = None

            # Random, non-repeating thumbnails (fallback to None if missing)
            if index < num_thumbnails:
                thumbnail_filename = shuffled_thumbnails[index]
                thumbnail_path = os.path.join(base_images_folder, thumbnail_filename)
                if not os.path.exists(thumbnail_path):
                    print(f"Warning: Thumbnail file not found: {thumbnail_path}")
                    thumbnail_path = None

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

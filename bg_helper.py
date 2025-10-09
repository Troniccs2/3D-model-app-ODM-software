# bg_helper.py
import os
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QWidget, QLabel, QGraphicsBlurEffect

_BG_ATTR = "_galaxy_bg_layer"
_OVER_ATTR = "_galaxy_overlay_layer"

def _find_background_image():
    # Use PRJ380/background.jpg (root next to main.py / bg_helper.py)
    here = os.path.dirname(os.path.abspath(__file__))
    cand = os.path.join(here, "background.jpg")
    return cand if os.path.exists(cand) else None

def _ensure_layers(host: QWidget):
    """Create (or reuse) 2 layers inside host:
       1) a background label with the wallpaper (optionally blurred)
       2) a translucent overlay for vignette + tint (glass-friendly)
    """
    # background
    bg = getattr(host, _BG_ATTR, None)
    if bg is None:
        bg = QLabel(host)
        bg.setObjectName("_galaxy_bg")
        bg.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        bg.setScaledContents(True)
        bg.lower()
        setattr(host, _BG_ATTR, bg)

    # overlay
    over = getattr(host, _OVER_ATTR, None)
    if over is None:
        over = QLabel(host)
        over.setObjectName("_galaxy_overlay")
        over.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        # subtle vignette + faint blue tint (spacey look)
        over.setStyleSheet("""
            QLabel#_galaxy_overlay {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(0, 0, 0, 40),
                    stop:0.5 rgba(16, 32, 64, 35),
                    stop:1 rgba(0, 0, 0, 60)
                );
                border-radius: 0px;
            }
        """)
        over.raise_()
        setattr(host, _OVER_ATTR, over)

    # keep layers sized with host
    def _sync_layers():
        r = host.rect()
        bg.setGeometry(r)
        over.setGeometry(r)

    # avoid stacking multiple events
    if not hasattr(host, "_galaxy_old_resize_event"):
        host._galaxy_old_resize_event = host.resizeEvent

        def _resize_event(e):
            host._galaxy_old_resize_event(e)
            _sync_layers()

        host.resizeEvent = _resize_event  # type: ignore

    _sync_layers()
    return bg, over

def _set_pixmap_scaled(label: QLabel, pix: QPixmap):
    if pix.isNull():
        label.clear()
        return
    label.setPixmap(pix)

def _load_wallpaper_pixmap(size_hint: QSize):
    path = _find_background_image()
    if not path:
        return QPixmap()
    pm = QPixmap(path)
    if pm.isNull():
        return pm
    # scale to cover (no distortion)
    return pm.scaled(size_hint, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)

def _apply_common(host: QWidget, blur_radius: int = 0):
    host.setAttribute(Qt.WA_StyledBackground, True)
    host.setStyleSheet("background: transparent;")
    bg, over = _ensure_layers(host)

    pm = _load_wallpaper_pixmap(host.size())
    _set_pixmap_scaled(bg, pm)

    # blur if asked
    if blur_radius > 0:
        eff = QGraphicsBlurEffect(host)
        eff.setBlurRadius(blur_radius)
        bg.setGraphicsEffect(eff)
    else:
        bg.setGraphicsEffect(None)

def apply_background(host: QWidget):
    """Sharp wallpaper on the given widget (window-wide)."""
    _apply_common(host, blur_radius=0)

def apply_background_blur(host: QWidget, radius: int = 20):
    """Blurred wallpaper on the given widget (nice behind content panels)."""
    _apply_common(host, blur_radius=radius)

# ---- Glass tokens (reusable QSS you can paste in setStyleSheet) ----
GLASS_PANEL_QSS = """
QFrame.glass, QWidget.glass {
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 18px;
}
QLabel, QFrame { background: transparent; color: #EAF2FF; }
QPushButton.primary {
    background: rgba(30, 144, 255, 0.9);
    color: white; border: none; border-radius: 12px;
    padding: 10px 18px; font-weight: 700;
}
QPushButton.primary:hover { background: rgba(70, 170, 255, 0.95); }
"""



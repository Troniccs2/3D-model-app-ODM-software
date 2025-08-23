# main.py

import sys
# Import your application class from the viewer_logic module
from viewer_logic import GLBViewerApp 

from PyQt5.QtWidgets import QApplication

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GLBViewerApp() 
    window.show()           
    sys.exit(app.exec_())   
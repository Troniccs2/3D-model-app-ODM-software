# main.py

import sys
# Import your application class from the viewer_logic module
from viewer_logic import GLBViewerApp 

from PyQt5.QtWidgets import QApplication

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GLBViewerApp() # Create an instance of your application window
    window.show()           # Display the window
    sys.exit(app.exec_())   # Start the PyQt event loop
import os
import subprocess
import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton,
    QFileDialog, QMessageBox
)

class ODMRunnerApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ODM Runner")
        self.setGeometry(300, 300, 400, 150)
        
        layout = QVBoxLayout()
        
        self.run_button = QPushButton("Select Folder & Run ODM")
        self.run_button.clicked.connect(self.select_folder_and_run_odm)
        layout.addWidget(self.run_button)
        
        self.setLayout(layout)

    def select_folder_and_run_odm(self):
        """Opens a folder dialog and executes the .bat file with the selected path."""
        
        # Get the path to the directory containing the images from the user
        folder_path = QFileDialog.getExistingDirectory(self, "Select Image Folder to Process")
        
        if not folder_path:
            QMessageBox.warning(self, "Cancelled", "Folder selection was cancelled.")
            return

        # Find the .bat file in the same directory as this Python script
        script_dir = os.path.dirname(os.path.abspath(__file__))
        bat_file_path = os.path.join(script_dir, "run_odm.bat")

        if not os.path.exists(bat_file_path):
            QMessageBox.critical(self, "Error", f"Could not find the file: {bat_file_path}")
            return

        # Execute the .bat file and pass the selected folder path as an argument
        try:
            # The subprocess.Popen command runs the .bat file without waiting for it to finish.
            # A new command window will open for the Docker process.
            subprocess.Popen([bat_file_path, folder_path])
            
            QMessageBox.information(
                self, 
                "ODM Process Started", 
                "The ODM process has been started. A command window should appear. "
                "Please wait for it to finish."
            )

        except Exception as e:
            QMessageBox.critical(self, "Execution Error", f"An error occurred: {e}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = ODMRunnerApp()
    window.show()
    sys.exit(app.exec_())
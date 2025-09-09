import os
import subprocess
import shutil
import platform
import logging
from PyQt5.QtCore import QThread, pyqtSignal

# Configure logging for better debugging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class ODMProcessor(QThread):
    """
    A QThread to run the OpenDroneMap process in the background.
    """
    progress_updated = pyqtSignal(int)
    processFinished = pyqtSignal(str)
    processError = pyqtSignal(str)
    
    def __init__(self, images_folder):
        super().__init__()
        self.images_folder = images_folder
        self.project_name = os.path.basename(images_folder)
        self.output_dir = os.path.join(os.path.dirname(images_folder), f"{self.project_name}_odm_results")

    def run(self):
        try:
            logging.info(f"Starting ODM process for images in: {self.images_folder}")
            
            # Create a dedicated output directory for the project
            if os.path.exists(self.output_dir):
                shutil.rmtree(self.output_dir)
            os.makedirs(self.output_dir)
            
            # Define paths for the Docker command
            images_vol = f"{self.images_folder}:/code/images"
            output_vol = f"{self.output_dir}:/code/output"
            
            # Build the Docker command
            command = [
                'docker', 'run', '--rm',
                '-v', images_vol,
                '-v', output_vol,
                'opendronemap/opendronemap',
                '--project-path', '/code/output',
                '--images-path', '/code/images',
                '--end-with', 'texturing'
            ]
            
            logging.info(f"Executing command: {' '.join(command)}")
            self.progress_updated.emit(5)
            
            # Using Popen to capture stdout in real-time
            process = subprocess.Popen(
                command, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.STDOUT, 
                universal_newlines=True, 
                bufsize=1
            )
            
            # Process the output line by line to update the progress bar
            output_lines = []
            for line in process.stdout:
                output_lines.append(line)
                self.progress_updated.emit(self.get_progress_from_output(line))
                logging.info(f"ODM Output: {line.strip()}")
            
            process.wait()
            
            if process.returncode != 0:
                error_output = "".join(output_lines)
                logging.error(f"ODM process failed with return code {process.returncode}")
                logging.error(f"Full output:\n{error_output}")
                self.processError.emit("The ODM process failed. Please ensure Docker is running and a good network connection is available.")
                return

            # Find the generated GLB file, which is created by ODM's texturing module
            glb_path = os.path.join(self.output_dir, 'texturing', 'odm_textured_model_geo.glb')
            
            if not os.path.exists(glb_path):
                self.processError.emit(f"ODM process finished, but the final GLB model was not found at {glb_path}.")
                return
                
            self.progress_updated.emit(100)
            self.processFinished.emit(glb_path)

        except FileNotFoundError:
            # This is the most likely error if 'docker' isn't in the system's PATH.
            self.processError.emit("Docker command not found. Please ensure Docker Desktop is installed and running.")
        except Exception as e:
            logging.error(f"An unexpected error occurred: {e}")
            self.processError.emit(f"An unexpected error occurred during the ODM process: {str(e)}")

    def get_progress_from_output(self, line):
        if "Running openmvg" in line:
            return 10
        elif "Running opensfm" in line:
            return 25
        elif "Running odm_meshing" in line:
            return 50
        elif "Running odm_texturing" in line:
            return 75
        return 0
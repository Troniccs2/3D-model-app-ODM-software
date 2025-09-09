import os
import subprocess
import shutil
import logging
from PyQt5.QtCore import QThread, pyqtSignal
import trimesh

# Configure logging for better debugging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class ODMProcessor(QThread):
    """
    A QThread to run the OpenDroneMap process and convert the output to GLB using Python.
    """
    progress_updated = pyqtSignal(int)
    processFinished = pyqtSignal(str)
    processError = pyqtSignal(str)
    
    def __init__(self, images_folder):
        super().__init__()
        self.images_folder = images_folder
        self.project_name = os.path.basename(images_folder)

    def run(self):
        try:
            logging.info(f"Starting ODM process for images in: {self.images_folder}")
            
            # Step 1: Run the OpenDroneMap process
            images_vol = f"{self.images_folder}:/data"
            
            odm_command = [
                'docker', 'run', '--rm', '-v', images_vol,
                'opendronemap/odm', '/data',
            ]
            
            logging.info(f"Executing ODM command: {' '.join(odm_command)}")
            self.progress_updated.emit(5)
            
            odm_process = subprocess.Popen(
                odm_command, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.STDOUT, 
                universal_newlines=True, 
                bufsize=1
            )
            
            output_lines = []
            for line in odm_process.stdout:
                output_lines.append(line)
                progress = self.get_progress_from_output(line)
                if progress > 0:
                    self.progress_updated.emit(progress)
                logging.info(f"ODM Output: {line.strip()}")
            
            odm_process.wait()
            
            if odm_process.returncode != 0:
                error_output = "".join(output_lines)
                logging.error(f"ODM process failed with return code {odm_process.returncode}")
                logging.error(f"Full output:\n{error_output}")
                self.processError.emit("The ODM process failed. Please check the terminal for more details.")
                return
            
            self.progress_updated.emit(95)
            logging.info("ODM process completed. Starting Python conversion to GLB.")
            
            # Step 2: Convert OBJ to GLB using a Python library (trimesh)
            odm_output_folder = os.path.join(self.images_folder, 'odm_texturing')
            
            # Use the correct OBJ filename with '_geo'
            obj_path = os.path.join(odm_output_folder, 'odm_textured_model_geo.obj')
            glb_path = os.path.join(odm_output_folder, 'odm_textured_model_geo.glb')
            
            logging.info(f"Looking for OBJ file at: {obj_path}")

            if not os.path.exists(obj_path):
                self.processError.emit(f"Conversion failed. The OBJ model was not found at {obj_path}.")
                return

            try:
                mesh = trimesh.load(obj_path, force='mesh')
                mesh.export(glb_path, file_type='glb')
                
            except Exception as e:
                logging.error(f"Trimesh conversion failed: {e}")
                self.processError.emit(f"Trimesh conversion failed: {e}")
                return

            if not os.path.exists(glb_path):
                 self.processError.emit(f"Conversion finished, but the final GLB model was not found at {glb_path}.")
                 return

            self.progress_updated.emit(100)
            self.processFinished.emit(glb_path)

        except FileNotFoundError:
            self.processError.emit("Docker command not found. Please ensure Docker Desktop is installed and running.")
        except Exception as e:
            logging.error(f"An unexpected error occurred: {e}")
            self.processError.emit(f"An unexpected error occurred during the ODM process: {str(e)}")

    def get_progress_from_output(self, line):
        if "Running OpenSfM" in line:
            return 25
        elif "Running OpenMVS" in line:
            return 50
        elif "Running odm_meshing" in line:
            return 75
        elif "Running odm_texturing" in line:
            return 90
        return 0
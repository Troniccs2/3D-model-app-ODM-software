import os
import subprocess
import trimesh
from PyQt5.QtCore import QThread, pyqtSignal

class ODMProcessor(QThread):
    # Signal emitted on success, passing the path to the final GLB file.
    processFinished = pyqtSignal(str)
    # Signal emitted on error, passing an error message.
    processError = pyqtSignal(str)

    def __init__(self, image_folder_path, parent=None):
        super().__init__(parent)
        self.image_folder_path = image_folder_path

    def run(self):
        try:
            # Step 1: Run the ODM process and wait for it to finish.
            self.run_bat_file()
            
            # Step 2: Find the OBJ file created by ODM.
            output_obj_path = self.find_odm_output()
            
            if output_obj_path:
                # Step 3: Convert the OBJ to GLB.
                glb_path = self.convert_obj_to_glb(output_obj_path)
                
                if glb_path:
                    # Emit success signal with the path to the new GLB.
                    self.processFinished.emit(glb_path)
                else:
                    self.processError.emit("Failed to convert OBJ to GLB.")
            else:
                self.processError.emit("Could not find ODM output files (.obj) in the folder.")
        
        except FileNotFoundError:
            self.processError.emit("The ODM .bat file or Docker is not found. Please check your setup.")
        except subprocess.CalledProcessError as e:
            self.processError.emit(f"ODM process failed with an error. Check the command output. Error: {e}")
        except Exception as e:
            self.processError.emit(f"An unexpected error occurred during processing: {e}")

    def run_bat_file(self):
        """Executes the .bat file and waits for it to finish."""
        script_dir = os.path.dirname(os.path.abspath(__file__))
        bat_file_path = os.path.join(script_dir, "assets", "run_odm.bat") 
        
        print(f"Starting ODM process via BAT file: {bat_file_path}")
        print(f"Image folder path: {self.image_folder_path}")

        subprocess.run([bat_file_path, self.image_folder_path], check=True)

    def find_odm_output(self):
        """Finds the ODM output .obj file within the image folder."""
        for root, dirs, files in os.walk(self.image_folder_path):
            for file in files:
                if file.endswith('.obj') and 'odm_textured_model_geo' in file:
                    print(f"Found OBJ file: {os.path.join(root, file)}")
                    return os.path.join(root, file)
        return None

    def convert_obj_to_glb(self, obj_path):
        """Converts an OBJ file to a GLB file using Trimesh."""
        glb_path = obj_path.replace('.obj', '.glb')
        
        try:
            print(f"Loading OBJ model from: {obj_path}")
            scene = trimesh.load(obj_path, force='scene')
            
            if scene is None:
                raise ValueError("Trimesh failed to load the OBJ file.")
            
            print(f"Exporting model to GLB: {glb_path}")
            scene.export(glb_path)
            
            print("Conversion to GLB completed successfully.")
            return glb_path
        except Exception as e:
            print(f"Conversion error: {e}")
            return None
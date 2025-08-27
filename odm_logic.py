import os
import subprocess
import trimesh
from PyQt5.QtCore import QThread, pyqtSignal

class ODMProcessor(QThread):
    progress_updated = pyqtSignal(int)
    processFinished = pyqtSignal(str)
    processError = pyqtSignal(str)

    def __init__(self, image_folder_path, parent=None):
        super().__init__(parent)
        self.image_folder_path = image_folder_path

    def run(self):
        try:
            self.run_bat_file()
            
            output_obj_path = self.find_odm_output()
            
            if output_obj_path:
                self.progress_updated.emit(90)
                glb_path = self.convert_obj_to_glb(output_obj_path)
                
                if glb_path:
                    self.progress_updated.emit(100)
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
        """Executes the .bat file and reads its output for progress updates."""
        script_dir = os.path.dirname(os.path.abspath(__file__))
        bat_file_path = os.path.join(script_dir, "assets", "run_odm.bat") 
        
        print(f"Starting ODM process via BAT file: {bat_file_path}")
        print(f"Image folder path: {self.image_folder_path}")

        proc = subprocess.Popen([bat_file_path, self.image_folder_path], 
                                stdout=subprocess.PIPE, 
                                stderr=subprocess.STDOUT, 
                                text=True,
                                bufsize=1)
        
        while True:
            line = proc.stdout.readline()
            if not line:
                break
            
            print(line.strip())

            # Update progress based on specific log messages
            if "Running openmvg stage" in line:
                self.progress_updated.emit(10)
            elif "Running opensfm stage" in line:
                self.progress_updated.emit(25)
            elif "Running odm_meshing" in line:
                self.progress_updated.emit(50)
            elif "Running odm_texturing" in line:
                self.progress_updated.emit(75)

        proc.wait()
        
        if proc.returncode != 0:
            raise subprocess.CalledProcessError(proc.returncode, proc.args)

    def find_odm_output(self):
        """Finds the ODM output .obj file within the image folder."""
        # Correct subdirectory name based on your finding
        odm_model_dir = os.path.join(self.image_folder_path, 'odm_texturing')
        
        if os.path.exists(odm_model_dir) and os.path.isdir(odm_model_dir):
            for file in os.listdir(odm_model_dir):
                if file.endswith('.obj') and 'odm_textured_model_geo' in file:
                    obj_path = os.path.join(odm_model_dir, file)
                    print(f"Found OBJ file: {obj_path}")
                    return obj_path
        
        print(f"ODM output directory not found or no OBJ file in: {odm_model_dir}")
        return None

    def convert_obj_to_glb(self, obj_path):
        """Converts an OBJ file to a GLB file using Trimesh."""
        # Define the GLB path to be in the same directory as the OBJ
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
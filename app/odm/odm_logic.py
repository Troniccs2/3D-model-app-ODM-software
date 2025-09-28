from __future__ import annotations
import os
import shutil
import subprocess
from pathlib import Path
from typing import Optional

from app.paths import DATASETS_DIR
from app.db_manager import DBManager

# Optional (only if you want OBJ -> GLB conversion)
try:
    import trimesh
except Exception:  # keep module optional
    trimesh = None


def _ensure_scene_dirs(scene_dir: Path) -> None:
    (scene_dir / "odm_outputs").mkdir(parents=True, exist_ok=True)
    (scene_dir / "qgis").mkdir(exist_ok=True)


def _scan_and_register_outputs(scene_name: str) -> None:
    """
    Look for common ODM artifacts and register them as assets.
    """
    db = DBManager()
    scene_dir = DATASETS_DIR / scene_name
    outdir = scene_dir / "odm_outputs"

    candidates = [
        ("orthophoto", ["orthophoto.tif", "odm_orthophoto.tif"]),
        ("mesh",       ["mesh.glb", "odm_textured_model.glb", "odm_textured_model.obj"]),
        ("pointcloud", ["point_cloud.las", "odm_georeferenced_model.ply", "odm_point_cloud.laz"]),
        ("dem",        ["dsm.tif", "dtm.tif"]),
        ("report",     ["report.pdf"]),
    ]

    for kind, names in candidates:
        for fname in names:
            fp = outdir / fname
            if fp.exists():
                # If we only have OBJ and trimesh is available, also emit a GLB for the viewer
                if kind == "mesh" and fp.suffix.lower() == ".obj" and trimesh is not None:
                    glb = outdir / "mesh.glb"
                    try:
                        m = trimesh.load(fp, force='mesh')
                        m.export(glb)
                        fp = glb
                    except Exception:
                        pass  # keep OBJ if conversion fails

                rel = f"{scene_name}/odm_outputs/{fp.name}"
                db.add_asset(scene_name, kind, rel, label=fp.name, size_bytes=fp.stat().st_size)
                break  # only register the first found for this kind


def run_odm_for_scene(scene_name: str,
                      use_batch: bool = True,
                      docker_image: str = "opendronemap/odm",
                      extra_args: Optional[list[str]] = None) -> None:
    """
    Process datasets/<scene_name>/images with ODM and put results into
    datasets/<scene_name>/odm_outputs, then register in DB.

    Strategy:
      - If use_batch=True and app/tools/run_odm.bat exists (Windows), call it.
      - Else try docker directly: `docker run ... opendronemap/odm ...`
    """
    scene_dir = DATASETS_DIR / scene_name
    images = scene_dir / "images"
    outdir = scene_dir / "odm_outputs"
    if not images.exists() or not any(images.iterdir()):
        raise FileNotFoundError(f"No images found in {images}")

    _ensure_scene_dirs(scene_dir)

    db = DBManager()
    db.upsert_scene(scene_name, str(scene_dir))
    db.set_scene_status(scene_name, "processing")
    db.log(None, "run_odm_start", scene_name, "ok")

    try:
        cmd = None
        env = os.environ.copy()
        extra_args = extra_args or []

        # 1) Preferred: Windows batch helper (your project)
        bat = Path(__file__).resolve().parents[1] / "tools" / "run_odm.bat"
        if use_batch and bat.exists():
            # Pass the *images* path; your BAT maps it inside the container
            cmd = [str(bat), str(images)]
            # run with shell=True so .bat executes properly on Windows
            subprocess.run(cmd, check=True, shell=True)

        else:
            # 2) Fallback: run docker directly (works on Win/Mac/Linux)
            # Mount the whole scene folder for both input and output.
            # Adjust ODM arguments to your setup as needed.
            cmd = [
                "docker", "run", "--rm",
                "-v", f"{str(scene_dir)}:/datasets/scene",
                docker_image,
                "--project-path", "/datasets",
                "scene",                       # project name equals folder "scene"
                "--images", "/datasets/scene/images",
                "--orthophoto"                 # example flag; add more as needed
            ] + extra_args

            subprocess.run(cmd, check=True)

        # If we reach here, ODM finished successfully
        _scan_and_register_outputs(scene_name)
        db.set_scene_status(scene_name, "processed")
        db.log(None, "run_odm_done", scene_name, "ok")

    except subprocess.CalledProcessError as e:
        db.set_scene_status(scene_name, "error")
        db.log(None, "run_odm_error", scene_name, "error", f"returncode={e.returncode}")
        raise
    except FileNotFoundError as e:
        db.set_scene_status(scene_name, "error")
        db.log(None, "run_odm_error", scene_name, "error", str(e))
        raise
    except Exception as e:
        db.set_scene_status(scene_name, "error")
        db.log(None, "run_odm_error", scene_name, "error", str(e))
        raise

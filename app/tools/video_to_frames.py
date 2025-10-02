# import cv2
# import os

# # Folder where videos are stored
# video_folder = r"C:\Users\ferre\OneDrive - belgiumcampus.ac.za\PRJ381\Video_To_Image"

# # Base path where frames should be saved
# base_output_folder = r"C:\Users\ferre\OneDrive - belgiumcampus.ac.za\PRJ381\ODM\datasets"

# # Frames per second to capture
# fps_to_capture = 8


# # Loop through all video files
# for filename in os.listdir(video_folder):
#     if filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
#         video_path = os.path.join(video_folder, filename)
#         video_name = os.path.splitext(filename)[0]
#         output_folder = os.path.join(base_output_folder, video_name, "images")

#         print(f"\nProcessing: {filename}")
#         os.makedirs(output_folder, exist_ok=True)

#         video = cv2.VideoCapture(video_path)
#         if not video.isOpened():
#             print(f"Failed to open {filename}")
#             continue

#         video_fps = video.get(cv2.CAP_PROP_FPS)
#         frame_interval = int(video_fps / fps_to_capture)

#         count = 0
#         saved = 0
#         while True:
#             ret, frame = video.read()
#             if not ret:
#                 break
#             if count % frame_interval == 0:
#                 frame_filename = f"frame_{saved:05d}.jpg"
#                 frame_path = os.path.join(output_folder, frame_filename)
#                 cv2.imwrite(frame_path, frame)
#                 saved += 1
#             count += 1

#         video.release()
#         print(f"Saved {saved} frames to {output_folder}")

# app/tools/video_to_frames.py
from __future__ import annotations
import argparse, json, math, sys
from pathlib import Path
import cv2

from app.paths import DATASETS_DIR, VIDEOS_DIR
from app.db_manager import DBManager

def progress(i, total, prefix="Frames", width=40):
    frac = 0 if total <= 0 else min(i / max(total,1), 1.0)
    blocks = int(frac * width)
    sys.stdout.write(f"\r{prefix}: [{'#'*blocks}{'-'*(width-blocks)}] {i}/{total}")
    sys.stdout.flush()

def ensure_scene_dirs(scene_dir: Path) -> Path:
    (scene_dir / "images").mkdir(parents=True, exist_ok=True)
    (scene_dir / "odm_outputs").mkdir(exist_ok=True)
    (scene_dir / "qgis").mkdir(exist_ok=True)
    return scene_dir / "images"

def extract_from_video(
    video_path: Path,
    images_dir: Path,
    frames: int | None = 600,
    fps_target: float | None = None,
) -> int:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened(): raise RuntimeError(f"Failed to open {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = (total / fps) if fps > 0 else 0

    if fps_target and fps_target > 0:
        interval = max(1, int(round(fps / fps_target))) if fps > 0 else 1
        target = math.ceil(duration * fps_target) if duration > 0 else total // interval or 1
    else:
        target = frames or 600
        fps_target = math.ceil(target / duration) if duration > 0 else 1
        interval = max(1, int(round(fps / fps_target))) if fps > 0 else 1

    saved = 0
    idx = 0
    while True:
        ok, frame = cap.read()
        if not ok: break
        if idx % interval == 0:
            out_name = f"frame_{saved:05d}.jpg"
            cv2.imwrite(str(images_dir / out_name), frame)
            saved += 1
            progress(saved, target)
            if frames and saved >= target:
                break
        idx += 1
    cap.release()
    sys.stdout.write("\n")
    return saved

def register_scene(scene_name: str, saved: int, source: Path):
    db = DBManager()
    scene_dir = DATASETS_DIR / scene_name
    db.upsert_scene(scene_name, str(scene_dir))
    db.set_scene_status(scene_name, "extracted")
    db.add_asset(scene_name, "image", f"{scene_name}/images", label=f"{saved} frames")
    db.log(None, "extract_frames", scene_name, "ok", f"saved={saved} source={source.name}")
    # metadata (optional)
    meta = {
        "source_video": str(source),
        "saved_frames": saved,
        "options": {"frames": saved}
    }
    (scene_dir / "metadata.json").write_text(json.dumps(meta, indent=2))

def process(input_path: Path, frames: int | None, fps: float | None, scene: str | None):
    if input_path.is_file():
        videos = [input_path]
    elif input_path.is_dir():
        videos = [p for p in input_path.iterdir() if p.suffix.lower() in {".mp4",".mov",".avi",".mkv"}]
    else:
        raise FileNotFoundError(f"Not a file/folder: {input_path}")

    for v in videos:
        scene_name = scene or v.stem
        images_dir = ensure_scene_dirs(DATASETS_DIR / scene_name)
        print(f"\nProcessing: {v.name} → {images_dir}")
        saved = extract_from_video(v, images_dir, frames=frames, fps_target=fps)
        register_scene(scene_name, saved, v)
        print(f"✅ Saved {saved} frames → {images_dir}")

def main(argv=None):
    ap = argparse.ArgumentParser(description="Extract frames for WebODM datasets.")
    ap.add_argument("--input", "-i", type=str, default=str(VIDEOS_DIR),
                    help="Video file or folder (default: input_videos)")
    ap.add_argument("--frames", type=int, help="Approx frames per video (e.g., 600)")
    ap.add_argument("--fps", type=float, help="Extract at fixed FPS (e.g., 8)")
    ap.add_argument("--scene", type=str, help="Force scene name (default: video file name)")
    args = ap.parse_args(argv)
    process(Path(args.input).resolve(), args.frames, args.fps, args.scene)

if __name__ == "__main__":
    main()

# # whole folder of videos
# python -m app.tools.video_to_frames --input input_videos --frames 600

# # single file with a custom scene name
# python -m app.tools.video_to_frames --input "input_videos/scene1.mp4" --frames 800 --scene Accident_A01

# # extract by FPS instead of target count
# python -m app.tools.video_to_frames --input input_videos --fps 8











# import cv2
# import os
# import math
# import sys
# import numpy as np

# # ==== STATIC SETTINGS ====
# VIDEO_FOLDER = r"C:\Users\ferre\OneDrive - belgiumcampus.ac.za\PRJ381\Video_To_Image"
# OUTPUT_FOLDER = r"C:\Users\ferre\OneDrive - belgiumcampus.ac.za\PRJ381\ODM\datasets"
# FRAMES_TO_EXTRACT = 600
# APPLY_GLARE_REDUCTION = True   # set to False if you want no glare removal

# # Tuning knobs for glare removal
# V_THRESH = 225
# S_INV_THRESH = 180
# INPAINT_RADIUS = 3
# DILATE = 1
# # ==========================

# def print_progress(current, total, prefix="Frames", bar_length=40):
#     progress = current / max(total, 1)
#     blocks = int(bar_length * progress)
#     sys.stdout.write(
#         f"\r{prefix}: [{'#' * blocks}{'-' * (bar_length - blocks)}] {current}/{total}"
#     )
#     sys.stdout.flush()

# def reduce_glare_frame(frame, v_thresh=225, s_inv_thresh=180, inpaint_radius=3, dilate=1):
#     hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
#     h, s, v = cv2.split(hsv)

#     _, mask_bright = cv2.threshold(v, v_thresh, 255, cv2.THRESH_BINARY)
#     _, mask_desat  = cv2.threshold(255 - s, s_inv_thresh, 255, cv2.THRESH_BINARY)
#     mask = cv2.bitwise_and(mask_bright, mask_desat)

#     kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5,5))
#     mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
#     if dilate > 0:
#         mask = cv2.morphologyEx(mask, cv2.MORPH_DILATE, kernel, iterations=dilate)

#     repaired = cv2.inpaint(frame, mask, inpaint_radius, cv2.INPAINT_TELEA)

#     lab = cv2.cvtColor(repaired, cv2.COLOR_BGR2LAB)
#     L, A, B = cv2.split(lab)
#     clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
#     L2 = clahe.apply(L)
#     out = cv2.cvtColor(cv2.merge([L2, A, B]), cv2.COLOR_LAB2BGR)
#     return out

# def process_videos():
#     for filename in os.listdir(VIDEO_FOLDER):
#         if filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
#             video_path = os.path.join(VIDEO_FOLDER, filename)
#             video_name = os.path.splitext(filename)[0]
#             output_folder = os.path.join(OUTPUT_FOLDER, video_name, "images")

#             print(f"\nProcessing: {filename}")
#             os.makedirs(output_folder, exist_ok=True)

#             video = cv2.VideoCapture(video_path)
#             if not video.isOpened():
#                 print(f"Failed to open {filename}")
#                 continue

#             fps = video.get(cv2.CAP_PROP_FPS)
#             total_frames = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
#             duration = total_frames / fps if fps and fps > 0 else 0

#             if duration <= 0:
#                 print("⚠ Could not determine video duration.")
#                 video.release()
#                 continue

#             fps_to_capture = math.ceil(FRAMES_TO_EXTRACT / duration)
#             frame_interval = max(1, int(round(fps / fps_to_capture)))

#             count = 0
#             saved = 0
#             while True:
#                 ret, frame = video.read()
#                 if not ret:
#                     break

#                 if count % frame_interval == 0:
#                     if APPLY_GLARE_REDUCTION:
#                         frame = reduce_glare_frame(
#                             frame,
#                             v_thresh=V_THRESH,
#                             s_inv_thresh=S_INV_THRESH,
#                             inpaint_radius=INPAINT_RADIUS,
#                             dilate=DILATE,
#                         )

#                     frame_filename = f"frame_{saved:05d}.jpg"
#                     frame_path = os.path.join(output_folder, frame_filename)
#                     cv2.imwrite(frame_path, frame)
#                     saved += 1
#                     print_progress(saved, FRAMES_TO_EXTRACT)

#                     if saved >= FRAMES_TO_EXTRACT:
#                         break
#                 count += 1

#             video.release()
#             print(f"\n✅ Saved {saved} frames to {output_folder}")

# if __name__ == "__main__":
#     process_videos()

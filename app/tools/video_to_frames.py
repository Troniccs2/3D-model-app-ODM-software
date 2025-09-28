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


import cv2
import os
import math
import sys

# Folder where videos are stored
video_folder = r"C:\Users\ferre\OneDrive - belgiumcampus.ac.za\PRJ381\Video_To_Image"

# Base path where frames should be saved
base_output_folder = r"C:\Users\ferre\OneDrive - belgiumcampus.ac.za\PRJ381\ODM\datasets"

# Target number of frames per video
frames_to_extract = 600

def print_progress(current, total, prefix="Frames", bar_length=40):
    """Draws a simple progress bar"""
    progress = current / max(total, 1)
    blocks = int(bar_length * progress)
    sys.stdout.write(
        f"\r{prefix}: [{'#' * blocks}{'-' * (bar_length - blocks)}] {current}/{total}"
    )
    sys.stdout.flush()

# Loop through all video files
for filename in os.listdir(video_folder):
    if filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
        video_path = os.path.join(video_folder, filename)
        video_name = os.path.splitext(filename)[0]
        output_folder = os.path.join(base_output_folder, video_name, "images")

        print(f"\nProcessing: {filename}")
        os.makedirs(output_folder, exist_ok=True)

        video = cv2.VideoCapture(video_path)
        if not video.isOpened():
            print(f"Failed to open {filename}")
            continue

        fps = video.get(cv2.CAP_PROP_FPS)
        total_frames = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0

        if duration <= 0:
            print("⚠ Could not determine video duration.")
            video.release()
            continue

        fps_to_capture = math.ceil(frames_to_extract / duration)
        frame_interval = max(1, int(round(fps / fps_to_capture)))

        count = 0
        saved = 0
        while True:
            ret, frame = video.read()
            if not ret:
                break
            if count % frame_interval == 0:
                frame_filename = f"frame_{saved:05d}.jpg"
                frame_path = os.path.join(output_folder, frame_filename)
                cv2.imwrite(frame_path, frame)
                saved += 1

                # Update progress bar when saving
                print_progress(saved, frames_to_extract)

                if saved >= frames_to_extract:
                    break
            count += 1

        video.release()
        print(f"\n✅ Saved {saved} frames to {output_folder}")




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

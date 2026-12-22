
import cv2
import os

# Video file location
video_path = "backend/test.mp4"

# Create folder to store extracted frames
output_folder = "backend/extracted_frames"
os.makedirs(output_folder, exist_ok=True)

# Open video
video = cv2.VideoCapture(video_path)

if not video.isOpened():
    print("Error: Cannot open video!")
    exit()

fps = video.get(cv2.CAP_PROP_FPS)

print("Video opened successfully!")
print("FPS:", fps)

frame_number = 0
saved_frames = 0

while True:

    success, frame = video.read()

    if not success:
        break

    # Extract one frame every second
    if frame_number % max(1, int(fps)) == 0:

        frame_path = os.path.join(
            output_folder,
            f"frame_{saved_frames}.jpg"
        )

        cv2.imwrite(frame_path, frame)

        saved_frames += 1

    frame_number += 1

video.release()

print("Total frames extracted:", saved_frames)
print("Frame extraction completed!")

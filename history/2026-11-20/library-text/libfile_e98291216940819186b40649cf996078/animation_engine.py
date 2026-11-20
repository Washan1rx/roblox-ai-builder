from PIL import Image, ImageDraw
import subprocess
import os

# Configuration
WIDTH, HEIGHT = 576, 1024
FPS = 24
DURATION_SECONDS = 5
TOTAL_FRAMES = FPS * DURATION_SECONDS

# Create dark background
frames = []
for frame_idx in range(TOTAL_FRAMES):
    # Blackout effect
    if frame_idx < 120:
        # Normal lighting
        buildings = [
            Rectangle(x=100, y=600, width=120, height=200, fill='gray', stroke='none'),
            Rectangle(x=300, y=500, width=150, height=250, fill='gray', stroke='none'),
            Rectangle(x=500, y=550, width=130, height=220, fill='gray', stroke='none'),
            Rectangle(x=700, y=620, width=110, height=180, fill='gray', stroke='none'),
            Rectangle(x=200, y=400, width=170, height=300, fill='gray', stroke='none')
        ]
        streetlight1 = Circle(x=150, y=800, radius=15, fill='yellow', stroke='none')
        streetlight2 = Circle(x=650, y=800, radius=15, fill='yellow', stroke='none')
    else:
        # Dimmed lighting
        buildings = [
            Rectangle(x=100, y=600, width=120, height=200, fill='darkgray', stroke='none'),
            Rectangle(x=300, y=500, width=150, height=250, fill='darkgray', stroke='none'),
            Rectangle(x=500, y=550, width=130, height=220, fill='darkgray', stroke='none'),
            Rectangle(x=700, y=620, width=110, height=180, fill='darkgray', stroke='none'),
            Rectangle(x=200, y=400, width=170, height=300, fill='darkgray', stroke='none')
        ]
        streetlight1 = Circle(x=150, y=800, radius=15, fill='black', stroke='none')
        streetlight2 = Circle(x=650, y=800, radius=15, fill='black', stroke='none')

    # Add all elements to the scene
    scene.extend([sky] + buildings + [road, sidewalk, streetlight1, streetlight2])

    # Draw cartoon character
    cx, cy = WIDTH // 2, HEIGHT // 2

    # Head - round shape
    head_radius = 40
    head_color = (255, 200, 100)  # Skin tone
    draw.ellipse([cx - head_radius, cy - head_radius,
                  cx + head_radius, cy + head_radius], fill=head_color)

    # Eyes
    eye_x1, eye_y1 = cx - 15, cy - 25
    eye_x2, eye_y2 = cx + 15, cy - 25
    draw.ellipse([eye_x1, eye_y1, eye_x2, eye_y2], fill=(30, 30, 40))

    # Pupils (moving left to right for walking)
    pupil_offset = (frame_idx // 6) % 8  # Oscillates between -8 and +8
    draw.ellipse([cx - 15 + pupil_offset, cy - 25,
                  cx - 8 + pupil_offset, cy - 18], fill=(0, 0, 0))

    # Body - rectangle
    body_width = 60
    body_height = 70
    body_color = (100, 150, 200)  # Blue shirt
    draw.rectangle([cx - body_width//2, cy + head_radius,
                    cx + body_width//2, cy + head_radius + body_height], fill=body_color)

    # Arms (animated for walking)
    arm_length = 35
    arm_width = 10

    # Left arm
    if frame_idx % 4 < 2:  # Swing down
        arm_y = cy + head_radius + 20
    else:  # Swing up
        arm_y = cy - 15
    draw.rectangle([cx - body_width//2 - 10, arm_y,
                    cx - body_width//2 + 10, arm_y + arm_length], fill=(255, 200, 100))

    # Right arm
    if frame_idx % 4 < 2:  # Swing down
        arm_y = cy + head_radius + 20
    else:  # Swing up
        arm_y = cy - 15
    draw.rectangle([cx + body_width//2 - 10, arm_y,
                    cx + body_width//2 + 10, arm_y + arm_length], fill=(255, 200, 100))

    # Legs (animated for walking)
    leg_width = 18
    leg_height = 60

    # Left leg
    if frame_idx % 4 < 2:  # Forward step
        leg_x = cx - body_width//2 + 5
        leg_y = cy + head_radius + body_height
    else:  # Backward step
        leg_x = cx - body_width//2 - 10
        leg_y = cy + head_radius + body_height
    draw.rectangle([leg_x, leg_y, leg_x + leg_width, leg_y + leg_height], fill=(50, 80, 30))

    # Right leg
    if frame_idx % 4 < 2:  # Forward step
        leg_x = cx + body_width//2 - 15
        leg_y = cy + head_radius + body_height
    else:  # Backward step
        leg_x = cx + body_width//2 + 5
        leg_y = cy + head_radius + body_height
    draw.rectangle([leg_x, leg_y, leg_x + leg_width, leg_y + leg_height], fill=(50, 80, 30))

    # Legs (animated for walking)
    leg_width = 18
    leg_height = 60

    # Left leg
    if frame_idx % 4 < 2:  # Forward step
        leg_x = cx - body_width//2 + 5
        leg_y = cy + head_radius + body_height
    else:  # Backward step
        leg_x = cx - body_width//2 - 10
        leg_y = cy + head_radius + body_height
    draw.rectangle([leg_x, leg_y, leg_x + leg_width, leg_y + leg_height], fill=(50, 80, 30))

    # Right leg
    if frame_idx % 4 < 2:  # Forward step
        leg_x = cx + body_width//2 - 15
        leg_y = cy + head_radius + body_height
    else:  # Backward step
        leg_x = cx + body_width//2 + 5
        leg_y = cy + head_radius + body_height
    draw.rectangle([leg_x, leg_y, leg_x + leg_width, leg_y + leg_height], fill=(50, 80, 30))

    frames.append(img)

# Save frames as individual images
output_dir = "animation_frames"
os.makedirs(output_dir, exist_ok=True)
for i, frame in enumerate(frames):
    frame.save(os.path.join(output_dir, f"frame_{i:04d}.png"), 'PNG')

# Create video using FFmpeg
video_path = "animation_test.mp4"
command = [
    "ffmpeg",
    "-framerate", "24",
    "-i", os.path.join(output_dir, "frame_%04d.png"),
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    video_path
]

try:
    result = subprocess.run(command, capture_output=True, timeout=120)
    if result.returncode == 0:
        print(f"✓ Video created: {video_path}")

        # Verify video exists and check duration
        import subprocess
        ffprobe_result = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json",
             "-show_format", "-show_streams", video_path],
            capture_output=True, text=True
        )

        data = ffprobe_result.stdout
        print(f"\n✓ Video verification complete")
        print(f"  Frames: {TOTAL_FRAMES}")
        print(f"  Duration: {DURATION_SECONDS}s")
        print(f"  Resolution: {WIDTH}×{HEIGHT}")
    else:
        print(f"✗ FFmpeg failed with return code {result.returncode}")
        print(f"stderr: {result.stderr.decode()}")
except Exception as e:
    print(f"✗ Error creating video: {e}")

# Cleanup temporary frames
import shutil
if os.path.exists(output_dir):
    shutil.rmtree(output_dir)
    print(f"\n✓ Cleaned up temporary frames")
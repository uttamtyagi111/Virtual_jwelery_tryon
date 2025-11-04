import cv2
import mediapipe as mp
import numpy as np

mp_face_mesh = mp.solutions.face_mesh

def overlay_necklace(user_image_path: str, necklace_image_path: str, output_path: str) -> str:
    user_img = cv2.imread(user_image_path)
    necklace_img = cv2.imread(necklace_image_path, cv2.IMREAD_UNCHANGED)

    if user_img is None or necklace_img is None:
        raise ValueError("Error loading images.")

    h, w, _ = user_img.shape

    with mp_face_mesh.FaceMesh(static_image_mode=True, max_num_faces=1, refine_landmarks=True) as face_mesh:
        rgb_img = cv2.cvtColor(user_img, cv2.COLOR_BGR2RGB)
        result = face_mesh.process(rgb_img)

        if not result.multi_face_landmarks:
            raise ValueError("No face detected!")

        landmarks = result.multi_face_landmarks[0].landmark

        # Key points for jawline and chin
        chin = landmarks[152]        # Chin tip
        jaw_left = landmarks[234]    # Left jaw
        jaw_right = landmarks[454]   # Right jaw

        # Convert to pixel coordinates
        chin_x, chin_y = int(chin.x * w), int(chin.y * h)
        jaw_left_x, jaw_left_y = int(jaw_left.x * w), int(jaw_left.y * h)
        jaw_right_x, jaw_right_y = int(jaw_right.x * w), int(jaw_right.y * h)

        # --- Estimate neck base (a bit below chin line) ---
        # Move downward along y-axis to approximate top of neck
        # --- Estimate neck base (a bit below chin line) ---
        # Move downward along y-axis to approximate top of neck
# --- Estimate neck base (a bit below chin line) ---
        neck_y = chin_y + int(0.15 * h)  # moved slightly more downward

        # Compute width across neck
        neck_width = int(abs(jaw_right_x - jaw_left_x) * 1.5)
        necklace_height = int(necklace_img.shape[0] * (neck_width / necklace_img.shape[1]))

        necklace_resized = cv2.resize(necklace_img, (neck_width, necklace_height))

        x_offset = int(chin_x - neck_width // 2)
        y_offset = neck_y - int(necklace_height // 2)

        # Ensure bounds
        x_offset = max(0, min(w - necklace_resized.shape[1], x_offset))
        y_offset = max(0, min(h - necklace_resized.shape[0], y_offset))

        output = overlay_image_alpha(user_img, necklace_resized, x_offset, y_offset)
        cv2.imwrite(output_path, output)
        return output_path


def overlay_image_alpha(background, overlay, x, y):
    """Overlay transparent PNG (with alpha) at position x,y."""
    bg = background.copy()
    h, w = overlay.shape[:2]

    if y + h > bg.shape[0] or x + w > bg.shape[1]:
        h = min(h, bg.shape[0] - y)
        w = min(w, bg.shape[1] - x)
        overlay = overlay[:h, :w]

    if overlay.shape[2] < 4:
        return bg

    alpha = overlay[:, :, 3] / 255.0
    for c in range(3):
        bg[y:y+h, x:x+w, c] = alpha * overlay[:, :, c] + (1 - alpha) * bg[y:y+h, x:x+w, c]
    return bg

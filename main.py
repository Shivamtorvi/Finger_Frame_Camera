import cv2
import mediapipe as mp
from collections import deque
import time
import os
from datetime import datetime


# ==================================================
# 1. SETUP
# ==================================================

cap = cv2.VideoCapture(0)

mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)


# ==================================================
# 2. SETTINGS
# ==================================================

# Stores the last 5 rectangle positions
# This helps reduce shaking
frame_history = deque(maxlen=5)

# Stability settings
STABILITY_THRESHOLD = 8
STABLE_TIME_REQUIRED = 1.0

stable_start_time = None

# Countdown settings
countdown_started = False
countdown_start_time = None

# Stores the rectangle position during countdown
locked_rectangle = None

# Prevents saving the same photo many times
photo_captured = False


# ==================================================
# 3. CREATE PHOTO FOLDER
# ==================================================

os.makedirs(
    "captured_photos",
    exist_ok=True
)


# ==================================================
# 4. MAIN LOOP
# ==================================================

while True:

    success, frame = cap.read()

    if not success:
        break


    frame = cv2.flip(frame, 1)

    rgb_frame = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )


    results = hands.process(rgb_frame)


   
    hand_points = []


    # ==================================================
    # 5. DETECT FINGERTIPS
    # ==================================================

    if results.multi_hand_landmarks:

        height, width, _ = frame.shape


        for hand_landmarks in results.multi_hand_landmarks:


            # ------------------------------
            # THUMB TIP
            # Landmark number 4
            # ------------------------------

            thumb = hand_landmarks.landmark[4]

            thumb_x = int(
                thumb.x * width
            )

            thumb_y = int(
                thumb.y * height
            )


            # ------------------------------
            # INDEX FINGER TIP
            # Landmark number 8
            # ------------------------------

            index = hand_landmarks.landmark[8]

            index_x = int(
                index.x * width
            )

            index_y = int(
                index.y * height
            )


            # Store coordinates
            hand_points.append({

                "thumb": (
                    thumb_x,
                    thumb_y
                ),

                "index": (
                    index_x,
                    index_y
                )

            })


    # ==================================================
    # 6. BEFORE COUNTDOWN
    # ==================================================

    if not countdown_started:


        # Continue only when exactly two hands are detected
        if len(hand_points) == 2:


            # Get all four fingertips
            all_points = [

                hand_points[0]["thumb"],
                hand_points[0]["index"],

                hand_points[1]["thumb"],
                hand_points[1]["index"]

            ]


            # Get all X coordinates
            x_values = [

                point[0]
                for point in all_points

            ]


            # Get all Y coordinates
            y_values = [

                point[1]
                for point in all_points

            ]


            # Find outer rectangle boundaries
            x1 = min(x_values)
            y1 = min(y_values)

            x2 = max(x_values)
            y2 = max(y_values)


            # ==================================================
            # 7. SMOOTH THE RECTANGLE
            # ==================================================

            frame_history.append(
                (x1, y1, x2, y2)
            )


            smooth_x1 = int(

                sum(
                    position[0]
                    for position in frame_history
                )

                / len(frame_history)

            )


            smooth_y1 = int(

                sum(
                    position[1]
                    for position in frame_history
                )

                / len(frame_history)

            )


            smooth_x2 = int(

                sum(
                    position[2]
                    for position in frame_history
                )

                / len(frame_history)

            )


            smooth_y2 = int(

                sum(
                    position[3]
                    for position in frame_history
                )

                / len(frame_history)

            )


            current_rectangle = (

                smooth_x1,
                smooth_y1,
                smooth_x2,
                smooth_y2

            )


            # ==================================================
            # 8. CHECK RECTANGLE STABILITY
            # ==================================================

            if len(frame_history) >= 2:


                previous_rectangle = (
                    frame_history[-2]
                )


                movement = max(

                    abs(
                        current_rectangle[0]
                        - previous_rectangle[0]
                    ),

                    abs(
                        current_rectangle[1]
                        - previous_rectangle[1]
                    ),

                    abs(
                        current_rectangle[2]
                        - previous_rectangle[2]
                    ),

                    abs(
                        current_rectangle[3]
                        - previous_rectangle[3]
                    )

                )


                # ----------------------------------
                # RECTANGLE IS ALMOST STILL
                # ----------------------------------

                if movement < STABILITY_THRESHOLD:


                    # Start stability timer
                    if stable_start_time is None:

                        stable_start_time = (
                            time.time()
                        )


                    stable_duration = (

                        time.time()
                        - stable_start_time

                    )


                    # ----------------------------------
                    # STABLE FOR 1 SECOND
                    # ----------------------------------

                    if (
                        stable_duration
                        >= STABLE_TIME_REQUIRED
                    ):


                        # Lock rectangle position
                        locked_rectangle = (
                            current_rectangle
                        )


                        # Start countdown
                        countdown_started = True


                        countdown_start_time = (
                            time.time()
                        )


                    else:


                        cv2.putText(

                            frame,

                            "Hold still...",

                            (30, 60),

                            cv2.FONT_HERSHEY_SIMPLEX,

                            1,

                            (0, 255, 255),

                            3

                        )


                # ----------------------------------
                # RECTANGLE MOVED
                # ----------------------------------

                else:

                    stable_start_time = None


            # ==================================================
            # 9. DRAW MOVING RECTANGLE
            # ==================================================

            cv2.rectangle(

                frame,

                (
                    smooth_x1,
                    smooth_y1
                ),

                (
                    smooth_x2,
                    smooth_y2
                ),

                (0, 255, 255),

                4

            )


        # Less than two hands detected
        else:

            frame_history.clear()

            stable_start_time = None


    # ==================================================
    # 10. COUNTDOWN STARTED
    # ==================================================

    else:


        # Get locked rectangle coordinates
        x1, y1, x2, y2 = (
            locked_rectangle
        )


        # Draw locked rectangle
        cv2.rectangle(

            frame,

            (x1, y1),

            (x2, y2),

            (0, 255, 255),

            4

        )


        # Calculate countdown time
        elapsed_time = (

            time.time()
            - countdown_start_time

        )


        # ==================================================
        # 11. COUNTDOWN
        # ==================================================

        if elapsed_time < 1:

            countdown_text = "3"


        elif elapsed_time < 2:

            countdown_text = "2"


        elif elapsed_time < 3:

            countdown_text = "1"


        else:

            countdown_text = "CAPTURE!"


            # ==================================================
            # 12. CAPTURE PHOTO
            # ==================================================

            if not photo_captured:


                # Crop only inside rectangle
                captured_photo = frame[
                    y1:y2,
                    x1:x2
                ].copy()


                # Create unique filename
                timestamp = (

                    datetime.now()
                    .strftime(
                        "%Y%m%d_%H%M%S"
                    )

                )


                filename = (

                    f"captured_photos/"
                    f"photo_{timestamp}.jpg"

                )


                # Save photo
                cv2.imwrite(
                    filename,
                    captured_photo
                )


                print(
                    f"Photo saved: {filename}"
                )


                # Prevent duplicate captures
                photo_captured = True


        # ==================================================
        # 13. SHOW COUNTDOWN TEXT
        # ==================================================

        text_size = cv2.getTextSize(

            countdown_text,

            cv2.FONT_HERSHEY_SIMPLEX,

            3,

            6

        )[0]


        # Center text horizontally
        text_x = (

            frame.shape[1]
            - text_size[0]

        ) // 2


        # Center text vertically
        text_y = (

            frame.shape[0]
            + text_size[1]

        ) // 2


        cv2.putText(

            frame,

            countdown_text,

            (text_x, text_y),

            cv2.FONT_HERSHEY_SIMPLEX,

            3,

            (0, 255, 255),

            6

        )


        # ==================================================
        # 14. RESET AFTER CAPTURE
        # ==================================================

        if elapsed_time >= 4:


            countdown_started = False

            countdown_start_time = None

            locked_rectangle = None

            stable_start_time = None

            photo_captured = False

            frame_history.clear()


    # ==================================================
    # 15. SHOW CAMERA
    # ==================================================

    cv2.imshow(

        "Finger Frame Camera",

        frame

    )


    # Press Q to quit
    if (
        cv2.waitKey(1) & 0xFF
        == ord("q")
    ):

        break


# ==================================================
# 16. CLEANUP
# ==================================================

cap.release()

hands.close()

cv2.destroyAllWindows()
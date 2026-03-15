import cv2
import mediapipe as mp
import vlc
import time
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from comtypes import CLSCTX_ALL

running = True


def stop():
    global running
    running = False


def run_gesture_control(video_path, update_ui):

    global running
    running = True

    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = interface.QueryInterface(IAudioEndpointVolume)

    last_vol_change = 0
    gesture_text = "None"

    player = vlc.MediaPlayer(video_path)
    player.play()

    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils

    hands = mp_hands.Hands(
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )

    cap = cv2.VideoCapture(0)

    def finger_status(hand_landmarks):

        tips = [4, 8, 12, 16, 20]
        pip = [3, 6, 10, 14, 18]

        status = []

        for t, p in zip(tips, pip):

            if hand_landmarks.landmark[t].y < hand_landmarks.landmark[p].y:
                status.append(True)
            else:
                status.append(False)

        return status

    while running:

        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        result = hands.process(rgb)

        if result.multi_hand_landmarks:

            for hand_landmarks, hand_info in zip(
                result.multi_hand_landmarks,
                result.multi_handedness
            ):

                mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

                fingers = finger_status(hand_landmarks)

                hand_label = hand_info.classification[0].label

                current_time = time.time()

                # PLAY (right hand open)
                if hand_label == "Right" and all(fingers):

                    gesture_text = "PLAY"

                    if player.get_state() != vlc.State.Playing:
                        player.play()

                # PAUSE (left hand open)
                elif hand_label == "Left" and all(fingers):

                    gesture_text = "PAUSE"

                    if player.get_state() == vlc.State.Playing:
                        player.pause()

                # PAUSE (index finger)
                elif fingers[1] and not any([fingers[0], fingers[2], fingers[3], fingers[4]]):

                    gesture_text = "PAUSE"

                    if player.get_state() == vlc.State.Playing:
                        player.pause()

                # EXIT (index + middle)
                elif fingers[1] and fingers[2] and not fingers[0] and not fingers[3] and not fingers[4]:

                    gesture_text = "EXIT"

                    player.stop()
                    running = False

                # VOLUME UP (right thumb)
                elif hand_label == "Right" and fingers[0] and not any(fingers[1:]):

                    gesture_text = "VOLUME UP"

                    if current_time - last_vol_change > 0.3:

                        current_vol = int(volume.GetMasterVolumeLevelScalar()*100)

                        new_vol = min(current_vol + 10, 100)

                        volume.SetMasterVolumeLevelScalar(new_vol/100, None)

                        update_ui("Volume", new_vol)

                        last_vol_change = current_time

                # VOLUME DOWN (left thumb)
                elif hand_label == "Left" and fingers[0] and not any(fingers[1:]):

                    gesture_text = "VOLUME DOWN"

                    if current_time - last_vol_change > 0.3:

                        current_vol = int(volume.GetMasterVolumeLevelScalar()*100)

                        new_vol = max(current_vol - 10, 0)

                        volume.SetMasterVolumeLevelScalar(new_vol/100, None)

                        update_ui("Volume", new_vol)

                        last_vol_change = current_time

                # BACK TO MENU (3 fingers)
                elif fingers[1] and fingers[2] and fingers[3] and not fingers[0] and not fingers[4]:

                    gesture_text = "BACK TO MENU"

                    player.stop()
                    running = False

        # Show detected gesture on camera
        cv2.putText(
            frame,
            f"Gesture: {gesture_text}",
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 255),
            2
        )

        cv2.imshow("Gesture Control Camera", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    player.stop()
    cap.release()
    cv2.destroyAllWindows()
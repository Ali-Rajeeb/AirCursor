import tkinter as tk
from threading import Thread
import cv2
import mediapipe as mp
import pyautogui
import math

class HandMouseControlApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Hand Mouse Control")

        self.start_button = tk.Button(root, text="Start", command=self.start_hand_mouse_control)
        self.start_button.pack()

        self.stop_button = tk.Button(root, text="Stop", command=self.stop_hand_mouse_control)
        self.stop_button.pack()

        self.cap = None
        self.is_running = False

        self.hand_thread = None

    def start_hand_mouse_control(self):
        self.cap = cv2.VideoCapture(0)
        self.is_running = True

        self.hand_thread = Thread(target=self.hand_mouse_control_thread)
        self.hand_thread.start()

    def stop_hand_mouse_control(self):
        self.is_running = False
        if self.cap:
            self.cap.release()

    def hand_mouse_control_thread(self):
        mp_hands = mp.solutions.hands
        hands = mp_hands.Hands()

        screen_width, screen_height = pyautogui.size()

        clicked = False
        click_threshold = 70  # İki tırnak arasındaki mesafe eşik değeri (deneme yanılma ile ayarlanabilir)

        while self.is_running:
            ret, frame = self.cap.read()

            height, width, _ = frame.shape
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            results = hands.process(rgb_frame)

            if results.multi_hand_landmarks:
                hand_landmarks = results.multi_hand_landmarks[0]
                index_finger_tip = hand_landmarks.landmark[8]
                middle_finger_tip = hand_landmarks.landmark[12]

                x_index, y_index = int(index_finger_tip.x * screen_width), int(index_finger_tip.y * screen_height)
                x_middle, y_middle = int(middle_finger_tip.x * screen_width), int(middle_finger_tip.y * screen_height)

                distance = math.sqrt((x_index - x_middle)**2 + (y_index - y_middle)**2)

                # Eğer iki tırnak birbirine yaklaşırsa ve daha önce tıklanmamışsa
                if distance < click_threshold and not clicked:
                    pyautogui.click(duration=0.3)  # Tıklama süresini artır
                    clicked = True
                elif distance >= click_threshold and clicked:
                    clicked = False

                pyautogui.moveTo(screen_width - x_index, y_index)

            cv2.imshow('Hand Mouse Control', frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    root = tk.Tk()
    app = HandMouseControlApp(root)
    root.mainloop()

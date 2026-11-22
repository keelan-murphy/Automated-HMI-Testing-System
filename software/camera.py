import cv2
from datetime import datetime
import os

frame = None

def on_click(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN and frame is not None:
        b, g, r = frame[y, x]
        print(f"x={x} y={y}  R={r} G={g} B={b}")

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Could not open the camera")
    raise SystemExit

os.makedirs("captures", exist_ok=True)

cv2.namedWindow("laptop camera")
cv2.setMouseCallback("laptop camera", on_click)

while True:
    ok, frame = cap.read()
    if not ok:
        break
    cv2.imshow("laptop camera", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    if key == ord("s"):
        name = datetime.now().strftime("captures/photo_%Y%m%d_%H%M%S_%f.png")
        cv2.imwrite(name, frame)
        print("saved", name)

cap.release()
cv2.destroyAllWindows()
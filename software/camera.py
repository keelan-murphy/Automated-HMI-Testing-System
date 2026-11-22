import cv2

frame = None

def on_click(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN and frame is not None:
        b, g, r = frame[y, x]
        print(f"x={x} y={y}  R={r} G={g} B={b}")

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Could not open the camera")
    raise SystemExit

cv2.namedWindow("laptop camera")
cv2.setMouseCallback("laptop camera", on_click)

while True:
    ok, frame = cap.read()
    if not ok:
        break
    cv2.imshow("laptop camera", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
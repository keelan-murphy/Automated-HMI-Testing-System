import cv2
from datetime import datetime
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BOXES_FILE = os.path.join(HERE, "light_boxes.json")

COLOURS = {
    "red": (0, 0, 255),
    "amber": (0, 140, 255),
    "green": (0, 180, 0),
}

frame = None
boxes = {"red": None, "amber": None, "green": None}
marking = None
drag_start = None
drag_now = None


def load_boxes():
    if not os.path.exists(BOXES_FILE):
        return
    with open(BOXES_FILE) as f:
        saved = json.load(f)
    for name in boxes:
        value = saved.get(name)
        if value:
            boxes[name] = value
    print("loaded boxes from", BOXES_FILE)


def save_boxes():
    with open(BOXES_FILE, "w") as f:
        json.dump(boxes, f, indent=2)
    print("saved boxes to", BOXES_FILE)


def box_from_drag(x0, y0, x1, y1):
    x = min(x0, x1)
    y = min(y0, y1)
    return [x, y, abs(x1 - x0), abs(y1 - y0)]


def draw_saved_boxes(img):
    for name, box in boxes.items():
        if not box:
            continue
        x, y, w, h = box
        colour = COLOURS[name]
        cv2.rectangle(img, (x, y), (x + w, y + h), colour, 2)
        cv2.putText(
            img, name, (x, max(20, y - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, colour, 2
        )


def on_click(event, x, y, flags, param):
    global drag_start, drag_now, frame

    if event == cv2.EVENT_LBUTTONDOWN:
        drag_start = (x, y)
        drag_now = (x, y)
        return

    if event == cv2.EVENT_MOUSEMOVE and drag_start is not None:
        drag_now = (x, y)
        return

    if event == cv2.EVENT_LBUTTONUP and drag_start is not None:
        x0, y0 = drag_start
        drag_start = None
        drag_now = None
        if abs(x - x0) < 8 and abs(y - y0) < 8:
            if frame is not None and 0 <= y < frame.shape[0] and 0 <= x < frame.shape[1]:
                b, g, r = frame[y, x]
                print(f"x={x} y={y}  R={r} G={g} B={b}")
            return
        if marking is None:
            print("Press r, a or g before dragging a box")
            return
        boxes[marking] = box_from_drag(x0, y0, x, y)
        save_boxes()
        print("saved", marking, "box", boxes[marking])


def main():
    global frame, marking

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Could not open the camera")
        raise SystemExit

    os.makedirs("captures", exist_ok=True)
    load_boxes()

    print("Click the camera window first, or the keys do nothing")
    print("r, then drag a box around the red light")
    print("a, then drag a box around the amber light")
    print("g, then drag a box around the green light")
    print("s saves a photo, q quits")

    cv2.namedWindow("laptop camera")
    cv2.setMouseCallback("laptop camera", on_click)

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        show = frame.copy()
        draw_saved_boxes(show)
        if drag_start is not None and drag_now is not None and marking is not None:
            cv2.rectangle(show, drag_start, drag_now, COLOURS[marking], 2)

        if marking:
            text = f"drag a box around the {marking} light"
        else:
            text = "press r, a or g"
        cv2.putText(
            show, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2
        )

        cv2.imshow("laptop camera", show)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("s"):
            name = datetime.now().strftime("captures/photo_%Y%m%d_%H%M%S_%f.png")
            cv2.imwrite(name, frame)
            print("saved", name)
        if key == ord("r"):
            marking = "red"
            print("Drag a box around the red light")
        if key == ord("a"):
            marking = "amber"
            print("Drag a box around the amber light")
        if key == ord("g"):
            marking = "green"
            print("Drag a box around the green light")

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
import cv2
import os

# Ask for student PRN
prn = input("Enter Student PRN: ")

# Create folder for this student
save_path = os.path.join("face_data", prn)

if not os.path.exists(save_path):
    os.makedirs(save_path)

cap = cv2.VideoCapture(0)

count = 0

print("Press 's' to save image. Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow("Face Registration", frame)

    key = cv2.waitKey(1)

    if key == ord('s'):
        img_path = os.path.join(save_path, f"{count}.jpg")
        cv2.imwrite(img_path, frame)
        print(f"Image {count} saved")
        count += 1

    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

import cv2

url = 'http://192.168.144.161:8080/video'
cap = cv2.VideoCapture(url)

num = 0

while cap.isOpened():

    success, img = cap.read()

    if not success:
        print("Failed to grab frame.")
        break

    # Rotate the frame
    img = cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)

    # Display the rotated frame
    cv2.imshow('Img', img)

    # Wait for key press
    k = cv2.waitKey(5) & 0xFF
    if k == ord('q'):  # 'q' key to quit
        print("Exiting...")
        break
    elif k == ord('s'):  # 's' key to save the frame
        cv2.imwrite('/Users/osmanflz/PycharmProjects/LazerProject/Test/Calibration/CheeseBoard_images/' + str(num) + '_yeni.png', img)
        print(f"Image {num} saved!")
        num += 1

# Release the video capture and close all OpenCV windows
cap.release()
cv2.destroyAllWindows()
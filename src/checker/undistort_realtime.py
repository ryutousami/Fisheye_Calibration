import numpy as np
import cv2
import sys
import os

# キャリブレーションステップの出力に置き換えてください
DIM = (1920, 1920)

K_L = np.array([[811.370029399374, 0.0, 948.3505959364047], [0.0, 809.9834423782485, 967.3846688948665], [0.0, 0.0, 1.0]])
D_L = np.array([[-0.036126121050835035], [-0.01873994244449421], [0.01218949725444149], [-0.003909690198361778]])
K_R = np.array([[812.4114668769246, 0.0, 953.0392561885333], [0.0, 811.0468216654845, 963.809937376775], [0.0, 0.0, 1.0]])
D_R = np.array([[-0.03360612724661877], [-0.030711242741204462], [0.0245412378661303], [-0.007993707483590781]])


def undistort(img):
    h, w = img.shape[:2]
    mid = w // 2

    right_img = img[:, :mid]
    left_img = img[:, mid:]

    map1_left, map2_left = cv2.fisheye.initUndistortRectifyMap(K_L, D_L, np.eye(3), K_L, (mid, h), cv2.CV_16SC2)
    map1_right, map2_right = cv2.fisheye.initUndistortRectifyMap(K_R, D_R, np.eye(3), K_R, (mid, h), cv2.CV_16SC2)

    undistorted_left = cv2.remap(left_img, map1_left, map2_left, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    undistorted_right = cv2.remap(right_img, map1_right, map2_right, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)

    return undistorted_left, undistorted_right

if __name__ == '__main__':
    cap = cv2.VideoCapture(0)  # 0をWebカメラのIDに変更してください

    if not cap.isOpened():
        print("エラー: Webカメラを開けませんでした。")
        sys.exit()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("エラー: フレームを読み取れませんでした。")
            break

        # カメラが結合されたステレオフレームを提供していると仮定
        undistorted_left, undistorted_right = undistort(frame)

        # 歪み補正されたフレームを表示
        cv2.imshow('Undistorted Left', undistorted_left)
        cv2.imshow('Undistorted Right', undistorted_right)

        # 'q'キーが押されたらループを終了
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # リソースを解放
    cap.release()
    cv2.destroyAllWindows()
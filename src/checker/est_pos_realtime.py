import cv2
import numpy as np
import sys
import os

# ==== カメラパラメータ ====
DIM = (1920, 1920)
K_L = np.array([[811.370029399374, 0.0, 948.3505959364047], [0.0, 809.9834423782485, 967.3846688948665], [0.0, 0.0, 1.0]])
D_L = np.array([[-0.036126121050835035], [-0.01873994244449421], [0.01218949725444149], [-0.003909690198361778]])
K_R = np.array([[812.4114668769246, 0.0, 953.0392561885333], [0.0, 811.0468216654845, 963.809937376775], [0.0, 0.0, 1.0]])
D_R = np.array([[-0.03360612724661877], [-0.030711242741204462], [0.0245412378661303], [-0.007993707483590781]])

# 姿勢推定用の内部パラメータ
distCoeffs = np.zeros((4, 1))

# ==== Charucoボードの定義 ====
ARUCO_DICT = cv2.aruco.DICT_6X6_250
SQUARES_VERTICALLY = 5
SQUARES_HORIZONTALLY = 3
SQUARE_LENGTH = 0.045
MARKER_LENGTH = 0.0373

dictionary = cv2.aruco.getPredefinedDictionary(ARUCO_DICT)
board = cv2.aruco.CharucoBoard(
    (SQUARES_VERTICALLY, SQUARES_HORIZONTALLY),
    SQUARE_LENGTH,
    MARKER_LENGTH,
    dictionary
)

charuco_params = cv2.aruco.CharucoParameters()
charuco_detector = cv2.aruco.CharucoDetector(board, charuco_params)

# ==== 歪み補正関数 ====
def undistort_stereo_frame(img):
    h, w = img.shape[:2]
    mid = w // 2
    
    left_img = img[:, mid:]
    right_img = img[:, :mid]
    
    map1_left, map2_left = cv2.fisheye.initUndistortRectifyMap(K_L, D_L, np.eye(3), K_L, (mid, h), cv2.CV_16SC2)
    map1_right, map2_right = cv2.fisheye.initUndistortRectifyMap(K_R, D_R, np.eye(3), K_R, (mid, h), cv2.CV_16SC2)
    
    undistorted_left = cv2.remap(left_img, map1_left, map2_left, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    undistorted_right = cv2.remap(right_img, map1_right, map2_right, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    
    return undistorted_left, undistorted_right

# ==== 姿勢推定関数 ====
def estimate_pose(image, camera_matrix):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    charuco_corners, charuco_ids, _, _ = charuco_detector.detectBoard(gray)
    
    if charuco_ids is None or len(charuco_ids) == 0:
        return None, None
    
    rvec = np.zeros((3, 1), dtype=np.float64)
    tvec = np.zeros((3, 1), dtype=np.float64)

    success = cv2.aruco.estimatePoseCharucoBoard(
        charucoCorners=charuco_corners,
        charucoIds=charuco_ids,
        board=board,
        cameraMatrix=camera_matrix,
        distCoeffs=distCoeffs,
        rvec=rvec,
        tvec=tvec
    )
    
    if not success:
        return None, None
    
    return rvec, tvec

def average_rvec(rvec1, rvec2):
    R1, _ = cv2.Rodrigues(rvec1)
    R2, _ = cv2.Rodrigues(rvec2)
    R_avg = (R1 + R2) / 2.0
    U, _, Vt = np.linalg.svd(R_avg)
    R_avg_ortho = U @ Vt
    rvec_avg, _ = cv2.Rodrigues(R_avg_ortho)
    return rvec_avg

def apply_offset_to_tvec(tvec, rvec, squares_vertical, squares_horizontal, square_length):
    offset_x = (squares_vertical - 1) * square_length / 2.0
    offset_y = (squares_horizontal - 1) * square_length / 2.0
    
    board_offset_vec = np.array([[offset_x],
                                 [offset_y],
                                 [0.0]], dtype=np.float64)
    
    R, _ = cv2.Rodrigues(rvec)
    tvec_corrected = tvec + R @ board_offset_vec
    return tvec_corrected

# ==== メイン処理 ====
if __name__ == '__main__':
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("エラー: Webカメラを開けません。")
        sys.exit()

    print("カメラ映像が表示されました。's'キーを押すと姿勢推定を開始し、'q'キーで終了します。")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("エラー: フレームを読み取れません。")
            break
            
        undistorted_left_live, undistorted_right_live = undistort_stereo_frame(frame)
        cv2.imshow('Live Undistorted Left', undistorted_left_live)
        cv2.imshow('Live Undistorted Right', undistorted_right_live)

        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('s'):
            print("キーが押されました。姿勢を推定しています...")
            
            undistorted_left_capture, undistorted_right_capture = undistort_stereo_frame(frame.copy())
            
            rvec_l, tvec_l = estimate_pose(undistorted_left_capture, K_L)
            rvec_r, tvec_r = estimate_pose(undistorted_right_capture, K_R)
            
            if tvec_l is not None and tvec_r is not None:
                rvec_avg = average_rvec(rvec_l, rvec_r)
                tvec_avg = (tvec_l + tvec_r) / 2.0
                
                tvec_avg_corrected = apply_offset_to_tvec(
                    tvec_avg,
                    rvec_avg,
                    SQUARES_VERTICALLY,
                    SQUARES_HORIZONTALLY,
                    SQUARE_LENGTH
                )

                print("\n=== 推定結果 ===")
                print(f"rvec: {np.array2string(rvec_avg.T, precision=3, separator=', ')}")
                print(f"tvec: {np.array2string(tvec_avg_corrected.T, precision=3, separator=', ')}\n")

                cv2.drawFrameAxes(undistorted_left_capture, K_L, distCoeffs, rvec_l, tvec_l, 0.05)
                cv2.drawFrameAxes(undistorted_right_capture, K_R, distCoeffs, rvec_r, tvec_r, 0.05)
                
                cv2.imshow('Captured & Estimated Left', undistorted_left_capture)
                cv2.imshow('Captured & Estimated Right', undistorted_right_capture)
                print("検出結果が表示されました。ウィンドウを閉じるには任意のキーを押してください。")
                cv2.waitKey(0)
                cv2.destroyWindow('Captured & Estimated Left')
                cv2.destroyWindow('Captured & Estimated Right')

            else:
                print("Charucoボードが検出されませんでした。")

        if key == ord('q'):
            print("プログラムを終了します。")
            break
            
    cap.release()
    cv2.destroyAllWindows()
import cv2
import numpy as np
import sys
import os

# ==== カメラパラメータ ====
cameraMatrix = np.array([[553.6137859100866, 0.0, 945.5201205876232],
                         [0.0, 553.577205612541, 1078.5273402919631],
                         [0.0, 0.0, 1.0]], dtype=np.float64)
distCoeffs = np.zeros((4, 1))  # 歪み補正済み画像なのでゼロでOK

# ==== Charucoボードの定義 ====
ARUCO_DICT = cv2.aruco.DICT_6X6_250
SQUARES_VERTICALLY = 5
SQUARES_HORIZONTALLY = 3
SQUARE_LENGTH = 0.0255     # 3cm
MARKER_LENGTH = 0.0173     # 2.5cm

dictionary = cv2.aruco.getPredefinedDictionary(ARUCO_DICT)
board = cv2.aruco.CharucoBoard(
    (SQUARES_VERTICALLY, SQUARES_HORIZONTALLY),
    SQUARE_LENGTH,
    MARKER_LENGTH,
    dictionary
)

# ==== 姿勢推定関数 ====
def estimate_pose(image_path):
    image = cv2.imread(image_path)
    if image is None:
        print(f"エラー: 画像 '{image_path}' を読み込めません。")
        return None, None

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    corners, ids, _ = cv2.aruco.detectMarkers(gray, dictionary)

    if ids is None or len(ids) == 0:
        print(f"{image_path}: ArUcoマーカーが検出されませんでした。")
        return None, None

    retval, charuco_corners, charuco_ids = cv2.aruco.interpolateCornersCharuco(
        markerCorners=corners,
        markerIds=ids,
        image=gray,
        board=board,
        cameraMatrix=cameraMatrix,
        distCoeffs=distCoeffs
    )

    if retval <= 0:
        print(f"{image_path}: Charucoコーナーの補間に失敗しました。")
        return None, None

    rvec = np.zeros((3, 1), dtype=np.float64)
    tvec = np.zeros((3, 1), dtype=np.float64)

    success = cv2.aruco.estimatePoseCharucoBoard(
        charucoCorners=charuco_corners,
        charucoIds=charuco_ids,
        board=board,
        cameraMatrix=cameraMatrix,
        distCoeffs=distCoeffs,
        rvec=rvec,
        tvec=tvec
    )

    if not success:
        print(f"{image_path}: 姿勢推定に失敗しました。")
        return None, None

    return rvec, tvec

def average_rvec(rvec1, rvec2):
    # ロドリゲス形式 → 回転行列
    R1, _ = cv2.Rodrigues(rvec1)
    R2, _ = cv2.Rodrigues(rvec2)

    # 回転行列の平均 → SVD による再直交化
    R_avg = (R1 + R2) / 2.0
    U, _, Vt = np.linalg.svd(R_avg)
    R_avg_ortho = U @ Vt  # 直交行列に修正

    # 平均回転行列 → ロドリゲス形式
    rvec_avg, _ = cv2.Rodrigues(R_avg_ortho)
    return rvec_avg

def apply_offset_to_tvec(tvec, rvec, squares_vertical, squares_horizontal, square_length):
    # 左上 → 中央下までの距離（ローカル座標）
    offset_x = squares_vertical * square_length / 2  # 横方向中央
    offset_y = squares_horizontal * square_length     # 縦方向一番下
    offset = np.array([[offset_x], [offset_y], [0]], dtype=np.float64)

    board_offset_vec = np.array([[offset_x],
                                 [offset_y],
                                 [0.0]], dtype=np.float64)

    # rvec → 回転行列
    R, _ = cv2.Rodrigues(rvec)

    # オフセットをカメラ座標系に変換
    tvec_corrected = tvec + R @ board_offset_vec
    return tvec_corrected


# ==== メイン処理 ====
if len(sys.argv) != 3:
    print("使用法: python est_pose.py <左目画像> <右目画像>")
    sys.exit(1)

left_path = sys.argv[1]
right_path = sys.argv[2]

rvec_l, tvec_l = estimate_pose(left_path)
rvec_r, tvec_r = estimate_pose(right_path)

if tvec_l is None or tvec_r is None:
    print("片目または両目の姿勢推定に失敗しました。")
    sys.exit(1)

rvec_avg = average_rvec(rvec_l, rvec_r)
tvec_avg = (tvec_l + tvec_r) / 2.0

tvec_avg_corrected = apply_offset_to_tvec(
    tvec_avg,
    rvec_avg,
    SQUARES_VERTICALLY,
    SQUARES_HORIZONTALLY,
    SQUARE_LENGTH
)


# ==== 結果出力 ====
print("=== 左目 rvec ===\n", rvec_l)
print("=== 右目 rvec ===\n", rvec_r)
print("=== 平均 rvec ===\n", rvec_avg)

print("左目 tvec:\n", tvec_l)
print("右目 tvec:\n", tvec_r)
print("両眼平均 tvec:\n", tvec_avg)

print("=== 中央下基準の tvec ===\n", tvec_avg_corrected)

# 保存
output_dir = "output"
os.makedirs(output_dir, exist_ok=True)

base_name = os.path.splitext(os.path.basename(left_path))[0].replace("_left", "")
text_output_path = os.path.join(output_dir, f"{base_name}_pose.txt")

with open(text_output_path, "w") as f:
    f.write("Left rvec:\n" + np.array2string(rvec_l, precision=6) + "\n")
    f.write("Right rvec:\n" + np.array2string(rvec_r, precision=6) + "\n")
    f.write("Average rvec:\n" + np.array2string(rvec_avg, precision=6) + "\n\n")

    f.write("Left tvec:\n" + np.array2string(tvec_l, precision=6) + "\n\n")
    f.write("Right tvec:\n" + np.array2string(tvec_r, precision=6) + "\n\n")
    f.write("Average tvec:\n" + np.array2string(tvec_avg, precision=6) + "\n")
    f.write("Average tvec (center-bottom adjusted):\n" +
            np.array2string(tvec_avg_corrected, precision=6) + "\n")

print(f"結果を保存しました: {text_output_path}")

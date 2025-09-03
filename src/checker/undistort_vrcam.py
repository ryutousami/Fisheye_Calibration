import numpy as np
import cv2
import sys
import os

# You should replace these 3 lines with the output in calibration step
DIM=(1920, 1920)
#K=np.array([[553.6137859100866, 0.0, 945.5201205876232], [0.0, 553.577205612541, 1078.5273402919631], [0.0, 0.0, 1.0]])
#D=np.array([[-0.005291827401246006], [-0.0025596595167282033], [0.010110964558132377], [-0.004348677382149365]])

K_L=np.array([[811.370029399374, 0.0, 948.3505959364047], [0.0, 809.9834423782485, 967.3846688948665], [0.0, 0.0, 1.0]])
D_L=np.array([[-0.036126121050835035], [-0.01873994244449421], [0.01218949725444149], [-0.003909690198361778]])
K_R=np.array([[812.4114668769246, 0.0, 953.0392561885333], [0.0, 811.0468216654845, 963.809937376775], [0.0, 0.0, 1.0]])
D_R=np.array([[-0.03360612724661877], [-0.030711242741204462], [0.0245412378661303], [-0.007993707483590781]])


def undistort(img_path):
    img = cv2.imread(img_path)
    h, w = img.shape[:2]
    mid = w // 2

    right_img = img[:, :mid]
    left_img = img[:, mid:]

    map1_left, map2_left = cv2.fisheye.initUndistortRectifyMap(K_L, D_L, np.eye(3), K_L, (mid, h), cv2.CV_16SC2)
    map1_right, map2_right = cv2.fisheye.initUndistortRectifyMap(K_R, D_R, np.eye(3), K_R, (mid, h), cv2.CV_16SC2)

    undistorted_left = cv2.remap(left_img, map1_left, map2_left, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    undistorted_right = cv2.remap(right_img, map1_right, map2_right, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)

    base = os.path.splitext(os.path.basename(img_path))[0]
    outdir = 'undistortLR'

    # 保存先ディレクトリが存在しなければ作成
    os.makedirs(outdir, exist_ok=True)

    # 個別に保存
    cv2.imwrite(os.path.join(outdir, f"{base}_left.png"), undistorted_left)
    cv2.imwrite(os.path.join(outdir, f"{base}_right.png"), undistorted_right)
if __name__ == '__main__':
    for p in sys.argv[1:]:
        undistort(p)

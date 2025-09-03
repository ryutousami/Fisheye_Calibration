import numpy as np
import cv2
import sys
import os

# You should replace these 3 lines with the output in calibration step
DIM=(1920, 2160)
#K=np.array([[553.6137859100866, 0.0, 945.5201205876232], [0.0, 553.577205612541, 1078.5273402919631], [0.0, 0.0, 1.0]])
#D=np.array([[-0.005291827401246006], [-0.0025596595167282033], [0.010110964558132377], [-0.004348677382149365]])

K=np.array([[553.955353553266, 0.0, 945.5372445378317], [0.0, 553.9595652018314, 1078.3623140972766], [0.0, 0.0, 1.0]])
D=np.array([[-0.006215615657406116], [-0.0014749930862488448], [0.009401369662383988], [-0.0039901810753093766]])


def undistort(img_path):
    img = cv2.imread(img_path)
    h, w = img.shape[:2]
    mid = w // 2

    right_img = img[:, :mid]
    left_img = img[:, mid:]

    # 左右共通のパラメータを使用
    map1, map2 = cv2.fisheye.initUndistortRectifyMap(K, D, np.eye(3), K, DIM, cv2.CV_16SC2)

    undistorted_left = cv2.remap(left_img, map1, map2, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    undistorted_right = cv2.remap(right_img, map1, map2, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)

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

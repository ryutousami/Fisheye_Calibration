import os
import numpy as np
import cv2

# ------------------------------
# パラメータ設定
ARUCO_DICT = cv2.aruco.DICT_6X6_250
SQUARES_VERTICALLY = 5
SQUARES_HORIZONTALLY = 3
SQUARE_LENGTH = 0.03        # 3cm
MARKER_LENGTH = 0.025       # 2.5cm

# 解像度設定
DPI = 300                   # dots per inch
MM_PER_INCH = 25.4
pixel_per_mm = DPI / MM_PER_INCH

# 物理サイズ→ピクセルに換算
width_mm = SQUARES_HORIZONTALLY * SQUARE_LENGTH * 1000
height_mm = SQUARES_VERTICALLY * SQUARE_LENGTH * 1000
LENGTH_PX = int(max(width_mm, height_mm) * pixel_per_mm)
MARGIN_PX = int(10 * pixel_per_mm)  # 10mmマージン

SAVE_NAME = 'ChArUco_5x5_3cm.png'
# ------------------------------

def create_and_save_new_board():
    dictionary = cv2.aruco.getPredefinedDictionary(ARUCO_DICT)
    board = cv2.aruco.CharucoBoard(
        (SQUARES_VERTICALLY, SQUARES_HORIZONTALLY),
        SQUARE_LENGTH,
        MARKER_LENGTH,
        dictionary
    )
    size_ratio = SQUARES_HORIZONTALLY / SQUARES_VERTICALLY
    img = cv2.aruco.CharucoBoard.generateImage(
        board,
        (LENGTH_PX, int(LENGTH_PX * size_ratio)),
        marginSize=MARGIN_PX
    )
    cv2.imshow("Charuco", img)
    cv2.waitKey(2000)
    cv2.destroyAllWindows()
    cv2.imwrite(SAVE_NAME, img)
    print(f"Saved: {SAVE_NAME}  [{width_mm:.1f}mm x {height_mm:.1f}mm]")

create_and_save_new_board()

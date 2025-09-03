# Fisheye Camera Calibration & Pose Estimation

This project provides a set of Python scripts for calibrating single and stereo fisheye cameras using a checkerboard pattern, and for performing pose estimation using a ChArUco board.

## Features

- Calibrate single and stereo fisheye cameras with a checkerboard pattern.
- Undistort images taken with fisheye lenses.
- Estimate the pose of a ChArUco board.
- Generate ChArUco boards for pose estimation.

## Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/ryutousami/Fisheye_Calibration.git
    cd Fisheye_Calibration
    ```

2.  **Create a virtual environment (recommended):**

    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install the required dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

## Usage

### 1. Camera Calibration (Checkerboard)

#### Single Camera Calibration

1.  **Prepare Calibration Images:**
    *   It is recommended to extract frames from a video of a checkerboard pattern to get a good set of calibration images.
    *   Place your calibration images in a directory (e.g., `src/checker/VRcam`).
2.  Update the `images` variable in `src/checker/calibrate.py` to point to your calibration images.
3.  Run the calibration script:

    ```bash
    python src/checker/calibrate.py
    ```

The script will output the camera matrix (K) and distortion coefficients (D).

#### Stereo Camera Calibration

1.  **Prepare Calibration Images:**
    *   Similar to the single camera calibration, it is recommended to extract frames from a video of a checkerboard pattern.
    *   Place your stereo calibration images in a directory (e.g., `src/checker/images`).
2.  Update the `image_folder` variable in `src/checker/stereo_calibrate.py` to point to your calibration images.
3.  Run the stereo calibration script:

    ```bash
    python src/checker/stereo_calibrate.py
    ```

The script will output the camera matrices (K1, K2), distortion coefficients (D1, D2), rotation matrix (R), and translation vector (T).

### 2. Pose Estimation (ChArUco)

#### Generate a ChArUco Board

1.  Edit the parameters in `src/checker/make_charuco.py` to match your desired board specifications.
2.  Run the script:

    ```bash
    python src/checker/make_charuco.py
    ```

This will generate a ChArUco board image named `ChArUco_5x5_3cm.png` in the project root directory.

#### Estimate Pose

1.  Open `src/checker/est_pose.py` and set the `cameraMatrix` with the values you obtained from the calibration step.
2.  Run the pose estimation script with the paths to your left and right images of the ChArUco board:

    ```bash
    python src/checker/est_pose.py path/to/your/left_image.png path/to/your/right_image.png
    ```

The script will output the rotation (rvec) and translation (tvec) vectors.

### 3. Undistort an Image

1.  Open `src/checker/undistort.py` and replace the `DIM`, `K`, and `D` variables with the values you obtained from the calibration step.
2.  Run the undistortion script with the path to the image you want to undistort:

    ```bash
    python src/checker/undistort.py path/to/your/image.png
    ```

The undistorted image will be saved in the `undistortLR` directory.

## Project Structure

```
.
├── calibenv
├── src
│   └── checker
│       ├── board
│       ├── canon
│       ├── output
│       ├── undistortimage
│       ├── undistortLR
│       ├── VRcam
│       ├── calibrate.py
│       ├── est_pos_realtime.py
│       ├── est_pose.py
│       ├── make_charuco.py
│       ├── stereo_calibrate.py
│       ├── undistort_realtime.py
│       ├── undistort_vrcam.py
│       └── undistort.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Dependencies

All the required Python packages are listed in the `requirements.txt` file.
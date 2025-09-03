# Fisheye Camera Calibration & Undistortion

This project provides a set of Python scripts for calibrating single and stereo fisheye cameras and undistorting images. It supports both checkerboard and ChArUco calibration patterns.

## Features

- Calibrate single fisheye cameras.
- Calibrate stereo fisheye cameras.
- Undistort images taken with fisheye lenses.
- Generate ChArUco calibration boards.
- Support for both checkerboard and ChArUco patterns.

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

### 1. Generate a ChArUco Board

To calibrate your camera using a ChArUco board, you first need to generate one.

1.  Edit the parameters in `src/checker/make_charuco.py` to match your desired board specifications.
2.  Run the script:

    ```bash
    python src/checker/make_charuco.py
    ```

This will generate a ChArUco board image named `ChArUco_5x5_3cm.png` in the project root directory.

### 2. Calibrate a Single Fisheye Camera

1.  **Prepare Calibration Images:**
    *   It is recommended to extract frames from a video to get a good set of calibration images. You can use a script to extract frames from a video file (e.g., `.mp4`).
    *   Place your calibration images in a directory (e.g., `src/checker/VRcam`).
2.  Update the `images` variable in `src/checker/calibrate.py` to point to your calibration images.
3.  Run the calibration script:

    ```bash
    python src/checker/calibrate.py
    ```

The script will output the camera matrix (K) and distortion coefficients (D).

### 3. Calibrate a Stereo Fisheye Camera

1.  **Prepare Calibration Images:**
    *   Similar to the single camera calibration, it is recommended to extract frames from a video.
    *   Place your stereo calibration images in a directory (e.g., `src/checker/images`).
2.  Update the `image_folder` variable in `src/checker/stereo_calibrate.py` to point to your calibration images.
3.  Run the stereo calibration script:

    ```bash
    python src/checker/stereo_calibrate.py
    ```

The script will output the camera matrices (K1, K2), distortion coefficients (D1, D2), rotation matrix (R), and translation vector (T).

### 4. Undistort an Image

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

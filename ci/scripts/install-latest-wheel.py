import os
import glob
import subprocess
import argparse

def install_latest_wheel(wheel_folder: str):
    """Find and install the latest wheel file from the specified folder."""
    wheel_files = sorted(glob.glob(os.path.join(wheel_folder, "*.whl")), key=os.path.getmtime, reverse=True)

    if not wheel_files:
        print(f"No wheel files found in {wheel_folder}.")
        return

    latest_wheel = wheel_files[0]

    try:
        subprocess.check_call(["pip", "install", "--no-cache-dir", latest_wheel])
        print(f"Successfully installed {latest_wheel}.")
    except subprocess.CalledProcessError as e:
        print(f"Failed to install {latest_wheel}. Error: {e}")
        raise e

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Install the latest wheel from a specified directory.")
    parser.add_argument('wheel_folder', type=str, help="Path to the directory containing wheel files.")
    args = parser.parse_args()

    install_latest_wheel(args.wheel_folder)
# Photobooth
This is a photobooth application built for a Raspberry Pi 4B using a Canon Powershot G9.

### Setup
Run the following commands to get started:
```
# 1. Install system libraries for gphoto2 and Pygame (SDL2)
sudo apt update
sudo apt install -y gphoto2 libgphoto2-dev libexif12 libltdl7 swig \
    libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev

# 2. Create project directory and virtual environment
mkdir -p ~/pi_photobooth/captures ~/pi_photobooth/assets
cd ~/pi_photobooth
python3 -m venv .venv
source .venv/bin/activate

# 3. Install Python packages inside the venv
pip install -r requirements.txt
```

### Canon PowerShot G9 Hardware Note:

1. Set the G9 mode dial to P, Av, Tv, or M (avoid Auto/Playback modes) and disable auto-power-off in the camera's wrench menu.

2. Raspberry Pi OS desktop mounts USB cameras via gvfs-gphoto2-volume-monitor. The camera.py module automatically terminates this process on startup so libgphoto2 can lock the USB port.
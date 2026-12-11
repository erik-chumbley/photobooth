# Photobooth
This is a photobooth application built for a Raspberry Pi 4B using a Canon Powershot G9.

### Setup
Run the following commands to get started:
```
sudo apt update
sudo apt install -y \
    gphoto2 \
    libgphoto2-dev \
    python3-venv \
    python3-dev \
    libsdl2-dev \
    libsdl2-image-dev \
    libsdl2-mixer-dev \
    libsdl2-ttf-dev \
    libfreetype6-dev \
    libjpeg-dev \
    zlib1g-dev \
    swig \
    liblgpio-dev
python -m venv .venv
source .venv\bin\activate
pip install -r requirements.txt
```
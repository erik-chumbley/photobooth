import io
import subprocess
import time
from datetime import datetime
from pathlib import Path
import gphoto2 as gp
import pygame

class CanonG9Camera:
    """Wrapper around python-gphoto2 tailored for the Canon PowerShot G9."""
    
    def __init__(self, save_dir: Path):
        self.save_dir = save_dir
        self.camera = None
        self.connected = False
        
    @staticmethod
    def release_os_usb_lock() -> None:
        """Kill Raspberry Pi OS gvfs volume monitors that block gphoto2 USB access."""
        for proc in ("gvfsd-gphoto2", "gvfs-gphoto2-volume-monitor"):
            subprocess.run(["pkill", "-f", proc], stderr=subprocess.DEVNULL, check=False)
        time.sleep(0.5)
    
    def connect(self) -> None:
        self.release_os_usb_lock()
        self.camera = gp.Camera()
        self.camera.init()
        self._enable_capture_mode()
        self.connected = True
    
    def _enable_capture_mode(self) -> None:
        """Extends the PowerShot G9 lens and enables PTP capture/liveview."""
        config = self.camera.get_config()
        try:
            capture_widget = config.get_child_by_name("capture")
            capture_widget.set_value(1)
            self.camera.set_config(config)
            time.sleep(1.5)  # Allow G9 lens mechanism time to extend
        except gp.GPhoto2Error:
            pass
        
    def get_preview_surface(self) -> pygame.Surface | None:
        """Captures a live viewfinder frame directly into a Pygame Surface."""
        if not self.connected:
            return None
        try:
            camera_file = self.camera.capture_preview()
            file_data = camera_file.get_data_and_size()
            image_stream = io.BytesIO(memoryview(file_data))
            return pygame.image.load(image_stream, "preview.jpg").convert()
        except gp.GPhoto2Error:
            return None
        
    def capture_high_res(self) -> Path:
        """Triggers the shutter, downloads the JPEG to disk, and cleans camera RAM."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest_path = self.save_dir / f"IMG_{timestamp}.jpg"
        
        file_path = self.camera.capture(gp.GP_CAPTURE_IMAGE)
        camera_file = self.camera.file_get(
            file_path.folder, file_path.name, gp.GP_FILE_TYPE_NORMAL
        )
        camera_file.save(str(dest_path))
        self.camera.file_delete(file_path.folder, file_path.name)
        return dest_path
    
    def close(self) -> None:
        if self.camera and self.connected:
            try:
                self.camera.exit()
            except gp.GPhoto2Error:
                pass
            self.connected = False
# engine/camera_system.py
from PyQt5.QtGui import QVector3D

class CameraSystem:
    def __init__(self):
        self.cameras = []
        self.active_camera = None
        self.camera_modes = ["orbit", "fps", "rts", "cinematic"]
        
    def add_camera(self, camera, make_active=False):
        self.cameras.append(camera)
        if make_active or not self.active_camera:
            self.active_camera = camera
    
    def set_cinematic_mode(self, target_object, duration=3.0):
        """Устанавливает cinematic camera вокруг объекта"""
        if not target_object:
            return
            
        transform = target_object.get_component(Transform)
        if not transform:
            return
            
        # Создаем cinematic camera
        cinematic_cam = Camera()
        cinematic_cam.position = QVector3D(transform.position[0] + 5, 
                                         transform.position[1] + 2,
                                         transform.position[2] + 5)
        cinematic_cam.target = QVector3D(*transform.position)
        
        self.add_camera(cinematic_cam, True)
        
        # Можно добавить анимацию движения камеры
    
    def follow_object(self, target_object, offset=QVector3D(0, 2, -5)):
        """Камера следует за объектом"""
        if not target_object or not self.active_camera:
            return
            
        transform = target_object.get_component(Transform)
        if not transform:
            return
            
        self.active_camera.position = QVector3D(
            transform.position[0] + offset.x(),
            transform.position[1] + offset.y(),
            transform.position[2] + offset.z()
        )
        self.active_camera.target = QVector3D(*transform.position)
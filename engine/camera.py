# engine/camera.py
from PyQt5.QtCore import QPoint
from PyQt5.QtGui import QVector3D
import numpy as np

class Camera:
    def __init__(self):
        self.position = QVector3D(0, 2, -8)
        self.target = QVector3D(0, 0, 0)
        self.up = QVector3D(0, 1, 0)
        self.fov = 45.0
        self.near_plane = 0.1
        self.far_plane = 100.0
        self.movement_speed = 0.1
        self.rotation_speed = 0.5
        
        # Для орбитальной камеры
        self.rotation_x = -30.0
        self.rotation_y = -45.0
        
        # Для FPS камеры
        self.yaw = -90.0
        self.pitch = 0.0
        self.first_mouse = True
        self.last_mouse_pos = QPoint()
        
    def process_keyboard(self, keys):
        from PyQt5.QtCore import Qt
        
        front = self.get_front_vector()
        right = self.get_right_vector()
        
        if keys.get(Qt.Key_W):
            self.position += front * self.movement_speed
        if keys.get(Qt.Key_S):
            self.position -= front * self.movement_speed
        if keys.get(Qt.Key_A):
            self.position -= right * self.movement_speed
        if keys.get(Qt.Key_D):
            self.position += right * self.movement_speed
        if keys.get(Qt.Key_Space):
            self.position += QVector3D(0, 1, 0) * self.movement_speed
        if keys.get(Qt.Key_Control):
            self.position -= QVector3D(0, 1, 0) * self.movement_speed
            
    def process_mouse(self, x, y):
        if self.first_mouse:
            self.last_mouse_pos = QPoint(x, y)
            self.first_mouse = False
            return
            
        xoffset = x - self.last_mouse_pos.x()
        yoffset = self.last_mouse_pos.y() - y
        self.last_mouse_pos = QPoint(x, y)
        
        xoffset *= self.rotation_speed
        yoffset *= self.rotation_speed
        
        self.yaw += xoffset
        self.pitch += yoffset
        
        if self.pitch > 89.0:
            self.pitch = 89.0
        if self.pitch < -89.0:
            self.pitch = -89.0
            
    def get_front_vector(self):
        front = QVector3D()
        front.setX(np.cos(np.radians(self.yaw)) * np.cos(np.radians(self.pitch)))
        front.setY(np.sin(np.radians(self.pitch)))
        front.setZ(np.sin(np.radians(self.yaw)) * np.cos(np.radians(self.pitch)))
        return front.normalized()
        
    def get_right_vector(self):
        front = self.get_front_vector()
        right = QVector3D.crossProduct(front, QVector3D(0, 1, 0))
        return right.normalized()
# engine/selection_system.py
import numpy as np
import OpenGL.GL as gl
from PyQt5.QtGui import QVector3D

class SelectionSystem:
    def __init__(self):
        self.selected_objects = []
        self.selection_buffer = []
        self.selection_mode = "object"  # object, vertex, edge, face
        
    def raycast_select(self, mouse_x, mouse_y, camera, viewport, objects):
        """Raycast для точного выбора объектов"""
        # Преобразуем координаты мыши в нормализованные координаты устройства
        x = (2.0 * mouse_x) / viewport[2] - 1.0
        y = 1.0 - (2.0 * mouse_y) / viewport[3]
        
        # Создаем луч из камеры
        ray_origin = camera.position
        ray_dir = self.screen_to_world(x, y, camera, viewport)
        
        closest_obj = None
        min_distance = float('inf')
        
        for obj in objects:
            transform = obj.get_component(Transform)
            if not transform:
                continue
                
            # Проверяем пересечение с bounding box
            intersection, distance = self.ray_aabb_intersection(
                ray_origin, ray_dir, transform
            )
            
            if intersection and distance < min_distance:
                min_distance = distance
                closest_obj = obj
        
        return closest_obj
    
    def screen_to_world(self, x, y, camera, viewport):
        """Преобразует экранные координаты в мировые"""
        # Матрицы проекции и modelview
        projection = gl.glGetDoublev(gl.GL_PROJECTION_MATRIX)
        modelview = gl.glGetDoublev(gl.GL_MODELVIEW_MATRIX)
        
        # Обратная матрица проекции * modelview
        inverse_mvp = np.linalg.inv(projection @ modelview)
        
        # Нормализованные координаты устройства
        ray_nds = np.array([x, y, 1.0, 1.0])
        
        # Преобразуем в мировые координаты
        ray_world = inverse_mvp @ ray_nds
        ray_world /= ray_world[3]
        
        return QVector3D(ray_world[0], ray_world[1], ray_world[2]).normalized()
    
    def ray_aabb_intersection(self, ray_origin, ray_dir, transform):
        """Проверка пересечения луча с AABB"""
        # Реализация алгоритма пересечения луча с боксом
        pass